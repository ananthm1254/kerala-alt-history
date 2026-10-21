"""Prototype ensemble benchmark for the planned economic engine (research only, not canon).

Representative workload, identical math on every backend:
  state per draw: TFP/capital/labour (R=76 taluks x S=24 sectors), prices (R), money, rate,
  households (R x H=60 = 10 deciles x 3 communities x urban/rural), world masses (W=8)
  annual step x T=79 (1948-2026), with a 12-month price/money sub-loop:
    (a) CES production + capital accumulation per (D,R,S)
    (b) 24x24 Leontief solve per draw (batched), regional allocation via location quotients,
        regional intermediate demand (batched matmul)
    (c) 84x84 gravity trade matrix + RAS balancing (RAS_IT iterations)
    (d) household income / consumption / poverty over (D,R,H)
    (e) wage-gap migration R x R per draw
    (f) shocks: numpy Generator(Philox), keys SeedSequence(ROOT, spawn_key=(engine, year, block))
        always drawn on the CPU in float64 and shipped to the backend (cast if float32).

Backends: numpy (f64/f32, vectorised over draws), mp (numpy chunks in spawned processes),
numba (prange over draws, f64), torch (cuda or cpu, f32/f64).

CLI (each `run` prints one JSON line; run each config in a fresh process for clean peak memory):
  python bench_ensemble.py run --backend numpy --dtype f64 --D 1000 --chunk 1000
  python bench_ensemble.py run --backend mp --procs 8 --D 1000 --chunk 128
  python bench_ensemble.py run --backend numba --threads 20 --D 1000
  python bench_ensemble.py run --backend torch --dtype f32 --D 10000 --chunk 10000
  python bench_ensemble.py rngbench | spawnbench | iobench | compare
"""
import os, sys, time, json, math, argparse, ctypes, hashlib
import numpy as np

R, S, W = 76, 24, 8
N = R + W
H = 60
T = 79
MONTHS = 12
ROOT = 20240815
ENGINES = ("tfp", "monsoon", "world", "io", "hh", "money", "price")
SHAPES = {"tfp": (R, S), "monsoon": (R,), "world": (W,), "io": (S, S), "hh": (R, H),
          "money": (MONTHS,), "price": (MONTHS, R)}
BLOCK = int(os.environ.get("KB_BLOCK", "16"))
RAS_IT = int(os.environ.get("KB_RAS_IT", "10"))
SRATE, DELTA = 0.15, 0.05
OUTDIR = os.environ.get("KB_OUT", r"C:\Users\anant\kerala-econ\bench-out")


# ----------------------------------------------------------------------------- memory
class _PMC(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]


def peak_mem_mb():
    """(peak working set MB, peak private commit MB) of this process (Windows)."""
    try:
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        pmc = _PMC(); pmc.cb = ctypes.sizeof(_PMC)
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(k32.GetCurrentProcess()),
                                                 ctypes.byref(pmc), pmc.cb)
        return round(pmc.PeakWorkingSetSize / 2**20, 1), round(pmc.PeakPagefileUsage / 2**20, 1)
    except Exception:
        return None, None


# ----------------------------------------------------------------------------- parameters
def build_params():
    """Static synthetic parameters (float64 numpy), deterministic. Not calibrated - shape only."""
    g = np.random.default_rng(1947)
    p = {}
    y = np.sort(g.uniform(0, 580, R))                      # km along the coast
    x = g.uniform(0, 1, R) * (40 + 80 * np.sin(y / 580 * np.pi))
    wxy = np.stack([g.uniform(-6000, 6000, W), g.uniform(1500, 9000, W)], 1)
    xy = np.concatenate([np.stack([x, y], 1), wxy], 0)
    dist = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)) + 5.0
    dp = dist ** -1.2
    np.fill_diagonal(dp, 0.0)
    p["distpow"] = dp
    gd = np.exp(-dist[:R, :R] / 80.0)
    np.fill_diagonal(gd, 0.0)
    p["gdist"] = gd
    p["A0"] = g.lognormal(0.0, 0.3, (R, S))
    p["K0"] = g.lognormal(2.0, 0.5, (R, S))
    p["L0"] = g.lognormal(1.0, 0.5, (R, S))
    p["a"] = g.uniform(0.25, 0.5, S)
    p["rho"] = g.uniform(-1.0, -0.2, S)
    p["g"] = g.uniform(0.005, 0.025, S)
    p["sig"] = g.uniform(0.01, 0.04, S)
    p["agri"] = (np.arange(S) < 4).astype(float)
    aio = g.uniform(0, 1, (S, S)) ** 3
    p["Aio"] = aio * (g.uniform(0.25, 0.55, S) / aio.sum(0))
    p["fd"] = g.dirichlet(np.full(S, 2.0))
    p["ex"] = g.dirichlet(np.full(S, 1.0))
    p["inv"] = g.dirichlet(np.full(S, 0.5))
    p["open"] = np.concatenate([np.full(R, 0.25), np.full(W, 0.02)])
    p["W0"] = g.lognormal(8.0, 0.5, W)
    p["wL"] = g.dirichlet(np.full(H, 3.0), R)
    p["wK"] = g.dirichlet(np.repeat(np.linspace(0.2, 3.0, 10), 6), R)
    p["popw"] = g.dirichlet(np.full(H, 20.0), R)
    p["mpc"] = np.repeat(np.linspace(0.95, 0.6, 10), 6)
    # poverty line: 60% of initial mean real per-capita income (fixed, computed once in f64)
    Y0 = p["A0"] * (p["a"] * p["K0"] ** p["rho"] + (1 - p["a"]) * p["L0"] ** p["rho"]) ** (1 / p["rho"])
    p["line"] = np.array(0.6 * Y0.sum() / (2.5 * p["L0"].sum()))
    p["I"] = np.eye(S)
    return p


# ----------------------------------------------------------------------------- shocks
BITGEN = os.environ.get("KB_BITGEN", "philox")


def _block_gen(eng, year, block):
    bg = {"philox": np.random.Philox, "pcg64": np.random.PCG64, "pcg64dxsm": np.random.PCG64DXSM,
          "sfc64": np.random.SFC64}[BITGEN]
    return np.random.Generator(bg(np.random.SeedSequence(ROOT, spawn_key=(eng, year, block))))


class ShockSource:
    """Shock for draw d, engine e, year t = block (d // BLOCK) of the stream keyed (e, t, block).
    Invariant to ensemble size, chunking, process count and backend (drawn on CPU, float64)."""

    def __init__(self, zero=False, threads=1):
        self.zero = zero
        self.threads = threads
        self.pool = None
        if threads > 1:
            from concurrent.futures import ThreadPoolExecutor
            self.pool = ThreadPoolExecutor(threads)

    def _one(self, eng, t, b):
        e = ENGINES[eng]
        return _block_gen(eng, t, b).standard_normal((BLOCK,) + SHAPES[e])

    def year(self, lo, hi, t):
        n = hi - lo
        if self.zero:
            return {e: np.zeros((n,) + SHAPES[e]) for e in ENGINES}
        b0, b1 = lo // BLOCK, (hi - 1) // BLOCK
        jobs = [(eng, t, b) for eng in range(len(ENGINES)) for b in range(b0, b1 + 1)]
        if self.pool is not None:
            arrs = list(self.pool.map(lambda j: self._one(*j), jobs))
        else:
            arrs = [self._one(*j) for j in jobs]
        out, k, nb = {}, 0, b1 - b0 + 1
        for eng, e in enumerate(ENGINES):
            blk = np.concatenate(arrs[k:k + nb], 0) if nb > 1 else arrs[k]
            k += nb
            s = lo - b0 * BLOCK
            out[e] = blk[s:s + n]
        return out


# ----------------------------------------------------------------------------- array ops
class NpOps:
    name = "numpy"

    def __init__(self, dtype):
        self.dtype = dtype

    def asarray(self, a): return np.asarray(a, dtype=self.dtype)
    def full(self, shape, v): return np.full(shape, v, dtype=self.dtype)
    exp = staticmethod(np.exp); log = staticmethod(np.log); sqrt = staticmethod(np.sqrt); tanh = staticmethod(np.tanh)
    def sum(self, x, ax): return x.sum(axis=ax)
    def solve(self, A, b): return np.linalg.solve(A, b[..., None])[..., 0]
    def relu(self, x): return np.maximum(x, 0)
    def clampmax(self, x, c): return np.minimum(x, c)
    def cat(self, xs, ax): return np.concatenate(xs, axis=ax)
    def tr(self, x): return np.swapaxes(x, -1, -2)
    def tonp(self, x): return np.asarray(x, dtype=np.float64)
    def copy(self, x): return x.copy()
    def sync(self): pass


class TorchOps:
    name = "torch"

    def __init__(self, dtype, device):
        import torch
        self.t = torch
        self.dtype = {np.float32: torch.float32, np.float64: torch.float64}[dtype]
        self.npdtype = dtype
        self.dev = torch.device(device)
        self.h2d = 0.0

    def asarray(self, a):
        if isinstance(a, np.ndarray):
            t0 = time.perf_counter()
            r = self.t.from_numpy(np.ascontiguousarray(a, dtype=self.npdtype)).to(self.dev)
            self.sync(); self.h2d += time.perf_counter() - t0
            return r
        return self.t.as_tensor(a, dtype=self.dtype, device=self.dev)

    def full(self, shape, v): return self.t.full(shape, v, dtype=self.dtype, device=self.dev)
    def exp(self, x): return self.t.exp(x)
    def log(self, x): return self.t.log(x)
    def sqrt(self, x): return self.t.sqrt(x)
    def tanh(self, x): return self.t.tanh(x)
    def sum(self, x, ax): return x.sum(dim=ax)
    def solve(self, A, b): return self.t.linalg.solve(A, b.unsqueeze(-1)).squeeze(-1)
    def relu(self, x): return self.t.clamp(x, min=0)
    def clampmax(self, x, c): return self.t.clamp(x, max=c)
    def cat(self, xs, ax): return self.t.cat(xs, dim=ax)
    def tr(self, x): return x.transpose(-1, -2)
    def tonp(self, x): return x.detach().to("cpu", self.t.float64).numpy()
    def copy(self, x): return x.clone()
    def sync(self):
        if self.dev.type == "cuda":
            self.t.cuda.synchronize()


def sigmoid(o, x):
    return 0.5 * (1 + o.tanh(0.5 * x))


# ----------------------------------------------------------------------------- vectorised model
def init_state(o, p, n):
    rep = lambda a: o.asarray(np.broadcast_to(a, (n,) + a.shape).copy())
    Y0 = p["A0"] * (p["a"] * p["K0"] ** p["rho"] + (1 - p["a"]) * p["L0"] ** p["rho"]) ** (1 / p["rho"])
    V0 = Y0.sum()
    return {"A": rep(p["A0"]), "K": rep(p["K0"]), "L": rep(p["L0"]), "P": o.full((n, R), 1.0),
            "Mn": o.full((n,), 1.0), "i": o.full((n,), 0.004), "C": o.full((n,), 0.7 * V0),
            "EX": o.full((n,), 0.1 * V0), "Wm": rep(p["W0"]), "gdp": o.full((n,), V0)}


def step_year(o, st, p, z, t):
    a, rho = p["a"], p["rho"]
    A = st["A"] * o.exp(p["g"] + p["sig"] * z["tfp"] + 0.08 * p["agri"] * z["monsoon"][:, :, None])
    K, L = st["K"], st["L"]
    # (a) CES production
    aK = a * K ** rho
    bL = (1 - a) * L ** rho
    den = aK + bL
    Y = A * den ** (1 / rho)
    sk = aK / den
    # (b) input-output
    Ad = p["Aio"] * o.exp(0.03 * z["io"])                       # (n,S,S)
    v = o.sum(Y, 1)                                             # (n,S) national value added
    V = o.sum(v, 1)
    f = p["fd"] * st["C"][:, None] + p["ex"] * st["EX"][:, None] + p["inv"] * (SRATE * V)[:, None]
    x = o.solve(p["I"] - Ad, f)                                 # gross output
    dp = x / (v / (1 - o.sum(Ad, 1)))                           # demand pressure
    Yr = o.sum(Y, 2)
    Lr = o.sum(L, 2)
    LQ = (Y / Yr[:, :, None]) / (v / V[:, None])[:, None, :]
    X = x[:, None, :] * LQ * (Yr / V[:, None])[:, :, None]      # regional gross output
    Dint = X @ o.tr(Ad)                                         # regional intermediate demand
    surplus = o.sum(X - Dint - f[:, None, :] * (Lr / o.sum(Lr, 1)[:, None])[:, :, None], 2)
    # capital accumulation
    MPK = sk * Y / K
    mM = o.sum(MPK * Y, (1, 2)) / V
    wts = o.sqrt(MPK / mM[:, None, None]) * o.sqrt(dp)[:, None, :]
    K = (1 - DELTA) * K + (SRATE * V)[:, None, None] * Y * wts / o.sum(Y * wts, (1, 2))[:, None, None]
    labinc = o.sum((1 - sk) * Y, 2)
    kinc = o.sum(sk * Y, 2)
    w = labinc / Lr
    # (c) gravity + RAS
    Wm = st["Wm"] * o.exp(0.03 + 0.02 * z["world"])
    m = o.cat([Yr, Wm], 1)
    openv = p["open"] * o.cat([1.0 + 0.5 * o.tanh(surplus / Yr), o.full((Wm.shape[0], W), 1.0)], 1)
    O = openv * m
    Dt = m * (o.sum(O, 1) / o.sum(m, 1))[:, None]
    Tm = (m ** 0.9)[:, :, None] * (m ** 0.8)[:, None, :] * p["distpow"]
    for _ in range(RAS_IT):
        Tm = Tm * (O / o.sum(Tm, 2))[:, :, None]
        Tm = Tm * (Dt / o.sum(Tm, 1))[:, None, :]
    EX = o.sum(Tm[:, :R, R:], (1, 2))
    nx = o.sum(Tm[:, :R, R:], 2) - o.sum(Tm[:, R:, :R], 1)
    # (d) households
    Npop = 2.5 * Lr
    inc = (p["wL"] * labinc[:, :, None] + p["wK"] * kinc[:, :, None]) * o.exp(0.05 * z["hh"] - 0.00125) \
        + p["popw"] * (0.1 * o.relu(nx))[:, :, None]
    yc = inc / (p["popw"] * Npop[:, :, None]) / st["P"][:, :, None]
    C = o.sum(p["mpc"] * inc, (1, 2))
    line = p["line"]
    pov = o.sum(p["popw"] * Npop[:, :, None] * sigmoid(o, (line - yc) / (0.1 * line)), (1, 2)) / o.sum(Npop, 1)
    # (e) migration
    rel = w[:, None, :] / w[:, :, None]
    fl = 0.01 * Lr[:, :, None] * o.relu(rel - 1) ** 1.5 * p["gdist"]
    sc = o.clampmax(0.02 * Lr / (o.sum(fl, 2) + 1e-12), 1.0)
    fl = fl * sc[:, :, None]
    Lrn = Lr - o.sum(fl, 2) + o.sum(fl, 1)
    L = L * (Lrn / Lr)[:, :, None] * math.exp(0.022 - 0.0003 * t)
    # monthly money / price block
    gy = o.log(V / st["gdp"]) / 12.0
    share = Yr / V[:, None]
    agr = o.sum(Y * p["agri"], 2) / Yr
    P, Mn, ir = st["P"], st["Mn"], st["i"]
    for k in range(MONTHS):
        mu = 0.006 + 0.002 * z["money"][:, k]
        Mn = Mn * o.exp(mu)
        pin = mu - gy - 0.5 * (ir - 0.004)
        Pn = o.exp(o.sum(share * o.log(P), 1))
        pir = pin[:, None] + 0.05 * o.log(Pn[:, None] / P) + 0.004 * z["price"][:, k, :] + 0.002 * agr * z["monsoon"]
        P = P * o.exp(pir)
        ir = 0.9 * ir + 0.1 * (0.003 + 1.5 * pin)
    Pn = o.exp(o.sum(share * o.log(P), 1))
    st.update(A=A, K=K, L=L, P=P, Mn=Mn, i=ir, C=C, EX=EX, Wm=Wm, gdp=V)
    return {"V": V, "Pn": Pn, "EX": EX, "Pov": pov, "C": C, "Yr": Yr}


OUTKEYS = ("V", "Pn", "EX", "Pov", "C")


def run_chunk_vec(o, pnp, lo, hi, src, timing):
    n = hi - lo
    p = {k: o.asarray(v) for k, v in pnp.items()}
    st = init_state(o, pnp, n)
    outs = {k: [] for k in OUTKEYS + ("Yr",)}
    for t in range(T):
        t0 = time.perf_counter()
        zn = src.year(lo, hi, t)
        t1 = time.perf_counter()
        z = {k: o.asarray(v) for k, v in zn.items()}
        t2 = time.perf_counter()
        r = step_year(o, st, p, z, t)
        for k in outs:
            outs[k].append(r[k])
        o.sync()
        t3 = time.perf_counter()
        timing["rng"] += t1 - t0; timing["h2d"] += t2 - t1; timing["compute"] += t3 - t2
    return {k: np.stack([o.tonp(a) for a in v], 1) for k, v in outs.items()}


# ----------------------------------------------------------------------------- numba
_NB = {}


def numba_kernel():
    if "step" not in _NB:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import bench_numba_kernel
        _NB["step"] = bench_numba_kernel.step
    return _NB["step"]


def run_chunk_numba(pnp, lo, hi, src, timing):
    step = numba_kernel()
    n = hi - lo
    o = NpOps(np.float64)
    st = init_state(o, pnp, n)
    st = {k: np.ascontiguousarray(v) for k, v in st.items()}
    outs = {k: np.empty((n, T)) for k in OUTKEYS}
    outs["Yr"] = np.empty((n, T, R))
    tmp = {k: np.empty(n) for k in OUTKEYS}
    tmpY = np.empty((n, R))
    q = pnp
    for t in range(T):
        t0 = time.perf_counter()
        z = src.year(lo, hi, t)
        t1 = time.perf_counter()
        step(t, st["A"], st["K"], st["L"], st["P"], st["Mn"], st["i"], st["C"], st["EX"], st["Wm"], st["gdp"],
             z["tfp"], z["monsoon"], z["world"], z["io"], z["hh"], z["money"], z["price"],
             q["g"], q["sig"], q["agri"], q["a"], q["rho"], q["Aio"], q["fd"], q["ex"], q["inv"], q["open"],
             q["distpow"], q["gdist"], q["wL"], q["wK"], q["popw"], q["mpc"], float(q["line"]),
             tmp["V"], tmp["Pn"], tmp["EX"], tmp["Pov"], tmp["C"], tmpY)
        for k in OUTKEYS:
            outs[k][:, t] = tmp[k]
        outs["Yr"][:, t] = tmpY
        t2 = time.perf_counter()
        timing["rng"] += t1 - t0; timing["compute"] += t2 - t1
    return outs


# ----------------------------------------------------------------------------- multiprocessing
def _mp_noop(_):
    return os.getpid()


def _mp_worker(args):
    lo, hi, dt, zero, rng_threads = args
    timing = {"rng": 0.0, "h2d": 0.0, "compute": 0.0}
    t0 = time.perf_counter()
    res = run_chunk_vec(NpOps(dt), build_params(), lo, hi, ShockSource(zero, rng_threads), timing)
    timing["wall"] = time.perf_counter() - t0
    return lo, res, timing, peak_mem_mb(), os.getpid()


# ----------------------------------------------------------------------------- driver
def run(args):
    dt = {"f32": np.float32, "f64": np.float64}[args.dtype]
    D, chunk = args.D, args.chunk or args.D
    info = {"backend": args.backend, "dtype": args.dtype, "D": D, "chunk": chunk, "zero": args.zero,
            "rng_threads": args.rng_threads, "block": BLOCK, "bitgen": BITGEN, "ras_it": RAS_IT,
            "OPENBLAS_NUM_THREADS": os.environ.get("OPENBLAS_NUM_THREADS"), "python": sys.version.split()[0],
            "numpy": np.__version__}
    timing = {"rng": 0.0, "h2d": 0.0, "compute": 0.0}
    pnp = build_params()
    chunks = [(lo, min(lo + chunk, D)) for lo in range(0, D, chunk)]
    parts = []
    t_start = time.perf_counter()
    if args.backend == "numpy":
        o, src = NpOps(dt), ShockSource(args.zero, args.rng_threads)
        for lo, hi in chunks:
            parts.append(run_chunk_vec(o, pnp, lo, hi, src, timing))
    elif args.backend == "numba":
        import numba
        if args.threads:
            numba.set_num_threads(args.threads)
        info["numba"] = numba.__version__; info["numba_threads"] = numba.get_num_threads()
        tc = time.perf_counter()
        run_chunk_numba(pnp, 0, 1, ShockSource(True), {"rng": 0, "compute": 0})   # compile / load cache
        info["numba_compile_s"] = round(time.perf_counter() - tc, 2)
        src = ShockSource(args.zero, args.rng_threads)
        t_start = time.perf_counter()
        for lo, hi in chunks:
            parts.append(run_chunk_numba(pnp, lo, hi, src, timing))
    elif args.backend == "torch":
        import torch
        o = TorchOps(dt, args.device)
        info["torch"] = torch.__version__
        if o.dev.type == "cuda":
            info["gpu"] = torch.cuda.get_device_name(0)
            torch.cuda.reset_peak_memory_stats()
            torch.zeros(1, device="cuda"); torch.linalg.solve(torch.eye(3, device="cuda"), torch.ones(3, 1, device="cuda"))
            torch.cuda.synchronize()
        src = ShockSource(args.zero, args.rng_threads)
        t_start = time.perf_counter()
        for lo, hi in chunks:
            parts.append(run_chunk_vec(o, pnp, lo, hi, src, timing))
        timing["h2d_param_and_shock"] = o.h2d
        if o.dev.type == "cuda":
            info["gpu_max_alloc_mb"] = round(torch.cuda.max_memory_allocated() / 2**20, 1)
            info["gpu_max_reserved_mb"] = round(torch.cuda.max_memory_reserved() / 2**20, 1)
    elif args.backend == "mp":
        import multiprocessing as mp
        ctx = mp.get_context("spawn")
        tp = time.perf_counter()
        pool = ctx.Pool(args.procs)
        pids = set(pool.map(_mp_noop, range(args.procs * 4), chunksize=1))
        info["pool_start_s"] = round(time.perf_counter() - tp, 3); info["workers_seen"] = len(pids)
        t_start = time.perf_counter()
        res = pool.map(_mp_worker, [(lo, hi, dt, args.zero, args.rng_threads) for lo, hi in chunks], chunksize=1)
        pool.close(); pool.join()
        res.sort(key=lambda r: r[0])
        parts = [r[1] for r in res]
        for r in res:
            for k in ("rng", "compute"):
                timing[k] += r[2][k]
        wpk = {}
        for r in res:
            wpk[r[4]] = max(wpk.get(r[4], 0), r[3][1] or 0)
        info["worker_peak_commit_mb_sum"] = round(sum(wpk.values()), 1)
        info["worker_peak_commit_mb_max"] = round(max(wpk.values()), 1)
        info["timing_note"] = "rng/compute summed over workers (CPU-seconds)"
    wall = time.perf_counter() - t_start
    out = {k: np.concatenate([pt[k] for pt in parts], 0) for k in parts[0]}
    info.update({k: round(v, 3) for k, v in timing.items()})
    info["wall_s"] = round(wall, 3)
    info["per_draw_ms"] = round(1000 * wall / D, 3)
    info["peak_ws_mb"], info["peak_commit_mb"] = peak_mem_mb()
    info["gdp_T_mean"] = float(out["V"][:, -1].mean())
    info["finite"] = bool(np.isfinite(out["V"]).all() and np.isfinite(out["Pov"]).all())
    if args.save:
        os.makedirs(OUTDIR, exist_ok=True)
        np.savez(os.path.join(OUTDIR, args.save + ".npz"), **out)
    print(json.dumps(info))
    if args.log:
        with open(args.log, "a") as fh:
            fh.write(json.dumps(info) + "\n")


# ----------------------------------------------------------------------------- micro benchmarks
def rngbench(args):
    """Cost of drawing one year's (or all years') shocks for D draws, several stream layouts."""
    global BLOCK
    D = args.D
    res = {"D": D, "numbers_per_draw_year": int(sum(np.prod(s) for s in SHAPES.values())), "bitgen": BITGEN}
    for blk in (16, 64, 256):
        for th in (1, 4, 8):
            BLOCK = blk
            src = ShockSource(False, th)
            t0 = time.perf_counter()
            for t in range(args.years):
                src.year(0, D, t)
            res[f"block{blk}_thr{th}_s"] = round(time.perf_counter() - t0, 3)
    # one persistent generator per (draw, engine), sequential years
    t0 = time.perf_counter()
    gens = [[np.random.Generator(np.random.Philox(np.random.SeedSequence(ROOT, spawn_key=(e, d))))
             for e in range(len(ENGINES))] for d in range(D)]
    res["perdraw_create_s"] = round(time.perf_counter() - t0, 3)
    t0 = time.perf_counter()
    for t in range(args.years):
        for d in range(D):
            for e, nm in enumerate(ENGINES):
                gens[d][e].standard_normal(SHAPES[nm])
    res["perdraw_thr1_s"] = round(time.perf_counter() - t0, 3)
    # per (draw, engine, year) SeedSequence (the 'spawn per engine-year' layout)
    t0 = time.perf_counter()
    for t in range(args.years):
        for d in range(D):
            for e, nm in enumerate(ENGINES):
                np.random.Generator(np.random.Philox(np.random.SeedSequence(ROOT, spawn_key=(e, t, d)))).standard_normal(SHAPES[nm])
    res["per_draw_engine_year_s"] = round(time.perf_counter() - t0, 3)
    # raw float32 generation for comparison
    n = D * res["numbers_per_draw_year"] * args.years
    for bn, bg in (("philox", np.random.Philox), ("pcg64", np.random.PCG64), ("pcg64dxsm", np.random.PCG64DXSM), ("sfc64", np.random.SFC64)):
        g = np.random.Generator(bg(1))
        t0 = time.perf_counter(); g.standard_normal(n); res[f"bulk_{bn}_f64_s"] = round(time.perf_counter() - t0, 3)
        t0 = time.perf_counter(); g.standard_normal(n, dtype=np.float32); res[f"bulk_{bn}_f32_s"] = round(time.perf_counter() - t0, 3)
    res["years"] = args.years
    BLOCK = 16
    src = ShockSource(False, 1)
    z = src.year(0, 3, 0)
    res["sha_first3_year0_tfp"] = hashlib.sha256(z["tfp"].tobytes()).hexdigest()[:16]
    res["numpy"] = np.__version__
    print(json.dumps(res))
    if args.log:
        with open(args.log, "a") as fh:
            fh.write(json.dumps(res) + "\n")


def torchrng(args):
    """GPU Philox (torch) generation speed and shock H2D transfer cost, for comparison."""
    import torch
    D, years = args.D, args.years
    npy = D * int(sum(np.prod(s) for s in SHAPES.values()))
    res = {"D": D, "years": years, "numbers": npy * years}
    g = torch.Generator(device="cuda"); g.manual_seed(ROOT)
    torch.cuda.synchronize()
    for dt in (torch.float32, torch.float64):
        t0 = time.perf_counter()
        for _ in range(years):
            torch.randn(npy, generator=g, device="cuda", dtype=dt)
        torch.cuda.synchronize()
        res[f"gpu_randn_{str(dt)[6:]}_s"] = round(time.perf_counter() - t0, 3)
    a64 = np.random.default_rng(0).standard_normal(npy)
    for nm, arr in (("f64", a64), ("f32", a64.astype(np.float32))):
        t0 = time.perf_counter()
        for _ in range(years):
            torch.from_numpy(arr).to("cuda"); torch.cuda.synchronize()
        res[f"h2d_pageable_{nm}_s"] = round(time.perf_counter() - t0, 3)
        pin = torch.from_numpy(arr).pin_memory()
        t0 = time.perf_counter()
        for _ in range(years):
            pin.to("cuda", non_blocking=True); torch.cuda.synchronize()
        res[f"h2d_pinned_{nm}_s"] = round(time.perf_counter() - t0, 3)
        res[f"bytes_per_year_{nm}_MB"] = round(arr.nbytes / 2**20, 1)
    print(json.dumps(res))
    if args.log:
        with open(args.log, "a") as fh:
            fh.write(json.dumps(res) + "\n")


def spawnbench(args):
    import multiprocessing as mp
    res = {}
    for P in (1, 4, 8, 12, 14):
        t0 = time.perf_counter()
        pool = mp.get_context("spawn").Pool(P)
        pool.map(_mp_noop, range(P * 4), chunksize=1)
        t1 = time.perf_counter()
        pool.close(); pool.join()
        res[f"P{P}_start_s"] = round(t1 - t0, 3); res[f"P{P}_total_s"] = round(time.perf_counter() - t0, 3)
    print(json.dumps(res))
    if args.log:
        with open(args.log, "a") as fh:
            fh.write(json.dumps(res) + "\n")


def iobench(args):
    src = os.path.join(OUTDIR, args.src + ".npz")
    d = dict(np.load(src))
    D = d["V"].shape[0]
    res = {"D": D, "src": args.src}
    summ = {k: d[k] for k in OUTKEYS}
    targets = {"local": r"C:\Users\anant\kerala-econ\io-test", "onedrive": r"C:\Users\anant\OneDrive\Documents\Claude\_kerala_io_test"}
    try:
        import pyarrow as pa, pyarrow.parquet as pq
    except Exception:
        pa = None
    for nm, folder in targets.items():
        os.makedirs(folder, exist_ok=True)
        for rep in range(args.reps):
            jobs = [("summary_npz", lambda f: np.savez(f, **summ), "s.npz"),
                    ("full_npz", lambda f: np.savez(f, **d), "f.npz"),
                    ("full_npz_compressed", lambda f: np.savez_compressed(f, **d), "fc.npz")]
            if pa is not None:
                def wpq(f, full):
                    dd, tt = np.meshgrid(np.arange(D), np.arange(T), indexing="ij")
                    cols = {"draw": dd.ravel(), "year": 1948 + tt.ravel()}
                    cols.update({k: summ[k].ravel() for k in OUTKEYS})
                    if full:
                        for r in range(R):
                            cols[f"Yr{r:02d}"] = d["Yr"][:, :, r].ravel()
                    pq.write_table(pa.table(cols), f, compression="zstd")
                jobs += [("summary_parquet", lambda f: wpq(f, False), "s.parquet"),
                         ("full_parquet_zstd", lambda f: wpq(f, True), "f.parquet")]
            for jn, fn, fname in jobs:
                path = os.path.join(folder, f"r{rep}_{fname}")
                t0 = time.perf_counter()
                fn(path)
                with open(path, "rb+") as fh:
                    os.fsync(fh.fileno())
                el = time.perf_counter() - t0
                key = f"{nm}_{jn}_s"
                res[key] = min(res.get(key, 1e9), round(el, 4))
                res[f"{jn}_MB"] = round(os.path.getsize(path) / 2**20, 2)
    print(json.dumps(res))
    if args.log:
        with open(args.log, "a") as fh:
            fh.write(json.dumps(res) + "\n")


def compare(args):
    ref = dict(np.load(os.path.join(OUTDIR, args.ref + ".npz")))
    rows = []
    for tag in args.tags:
        x = dict(np.load(os.path.join(OUTDIR, tag + ".npz")))
        n = min(x["V"].shape[0], ref["V"].shape[0])
        r = {"tag": tag, "vs": args.ref, "draws": n}
        for k in ("V", "Pn", "EX", "Pov", "C"):
            a, b = x[k][:n], ref[k][:n]
            rel = np.abs(a / b - 1)
            r[f"{k}_maxrel_T"] = float(rel[:, -1].max())
            r[f"{k}_maxrel_path"] = float(rel.max())
        a, b = x["Yr"][:n], ref["Yr"][:n]
        r["Yr_maxrel_path"] = float(np.abs(a / b - 1).max())
        rows.append(r)
        print(json.dumps(r))
        if args.log:
            with open(args.log, "a") as fh:
                fh.write(json.dumps(r) + "\n")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("run")
    a.add_argument("--backend", choices=["numpy", "numba", "torch", "mp"], default="numpy")
    a.add_argument("--dtype", choices=["f32", "f64"], default="f64")
    a.add_argument("--D", type=int, default=100)
    a.add_argument("--chunk", type=int, default=0)
    a.add_argument("--procs", type=int, default=8)
    a.add_argument("--threads", type=int, default=0)
    a.add_argument("--rng-threads", type=int, default=1)
    a.add_argument("--device", default="cuda")
    a.add_argument("--zero", action="store_true", help="zero shocks (deterministic canon path)")
    a.add_argument("--save", default="")
    a.add_argument("--log", default="")
    b = sub.add_parser("rngbench"); b.add_argument("--D", type=int, default=1000); b.add_argument("--years", type=int, default=5); b.add_argument("--log", default="")
    b = sub.add_parser("torchrng"); b.add_argument("--D", type=int, default=1000); b.add_argument("--years", type=int, default=79); b.add_argument("--log", default="")
    b = sub.add_parser("spawnbench"); b.add_argument("--log", default="")
    b = sub.add_parser("iobench"); b.add_argument("--src", required=True); b.add_argument("--reps", type=int, default=3); b.add_argument("--log", default="")
    b = sub.add_parser("compare"); b.add_argument("--ref", required=True); b.add_argument("tags", nargs="+"); b.add_argument("--log", default="")
    args = ap.parse_args()
    {"run": run, "rngbench": rngbench, "torchrng": torchrng, "spawnbench": spawnbench,
     "iobench": iobench, "compare": compare}[args.cmd](args)


if __name__ == "__main__":
    main()
