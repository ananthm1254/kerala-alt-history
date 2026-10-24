"""Numba kernel for bench_ensemble.py (separate module so cache=True works). Same math as step_year()."""
import numpy as np
from bench_ensemble import R, S, W, N, H, MONTHS, RAS_IT, SRATE, DELTA
from numba import njit, prange

@njit(cache=True)
def gsolve(M, f):
    n = f.shape[0]
    x = f.copy()
    for k in range(n):
        pv = k; mx = abs(M[k, k])
        for i in range(k + 1, n):
            if abs(M[i, k]) > mx:
                mx = abs(M[i, k]); pv = i
        if pv != k:
            for j in range(n):
                tmp = M[k, j]; M[k, j] = M[pv, j]; M[pv, j] = tmp
            tmp = x[k]; x[k] = x[pv]; x[pv] = tmp
        for i in range(k + 1, n):
            fc = M[i, k] / M[k, k]
            for j in range(k, n):
                M[i, j] -= fc * M[k, j]
            x[i] -= fc * x[k]
    for k in range(n - 1, -1, -1):
        s = x[k]
        for j in range(k + 1, n):
            s -= M[k, j] * x[j]
        x[k] = s / M[k, k]
    return x

@njit(parallel=True, cache=True)
def step(t, A, K, L, P, Mn, IR, C, EX, Wm, GDP, ztfp, zmon, zworld, zio, zhh, zmoney, zprice,
         g, sig, agri, a, rho, Aio, fd, ex, inv, openv, distpow, gdist, wL, wK, popw, mpc, line,
         oV, oPn, oEX, oPov, oC, oYr):
    n = A.shape[0]
    egrow = np.exp(0.022 - 0.0003 * t)
    for d in prange(n):
        Y = np.empty((R, S)); sk = np.empty((R, S)); v = np.zeros(S)
        for r in range(R):
            for s in range(S):
                A[d, r, s] = A[d, r, s] * np.exp(g[s] + sig[s] * ztfp[d, r, s] + 0.08 * agri[s] * zmon[d, r])
                aK = a[s] * K[d, r, s] ** rho[s]
                bL = (1 - a[s]) * L[d, r, s] ** rho[s]
                den = aK + bL
                Y[r, s] = A[d, r, s] * den ** (1 / rho[s])
                sk[r, s] = aK / den
                v[s] += Y[r, s]
        V = 0.0
        for s in range(S):
            V += v[s]
        Ad = np.empty((S, S)); Mx = np.empty((S, S)); colsum = np.zeros(S)
        for i in range(S):
            for j in range(S):
                Ad[i, j] = Aio[i, j] * np.exp(0.03 * zio[d, i, j])
                colsum[j] += Ad[i, j]
                Mx[i, j] = -Ad[i, j]
            Mx[i, i] += 1.0
        f = np.empty(S)
        for s in range(S):
            f[s] = fd[s] * C[d] + ex[s] * EX[d] + inv[s] * (SRATE * V)
        x = gsolve(Mx, f)
        dp = np.empty(S)
        for s in range(S):
            dp[s] = x[s] / (v[s] / (1 - colsum[s]))
        Yr = np.zeros(R); Lr = np.zeros(R)
        for r in range(R):
            for s in range(S):
                Yr[r] += Y[r, s]; Lr[r] += L[d, r, s]
        Ltot = 0.0
        for r in range(R):
            Ltot += Lr[r]
        X = np.empty((R, S))
        for r in range(R):
            for s in range(S):
                LQ = (Y[r, s] / Yr[r]) / (v[s] / V)
                X[r, s] = x[s] * LQ * (Yr[r] / V)
        surplus = np.zeros(R)
        for r in range(R):
            for i in range(S):
                di = 0.0
                for j in range(S):
                    di += X[r, j] * Ad[i, j]
                surplus[r] += X[r, i] - di - f[i] * (Lr[r] / Ltot)
        # capital
        mM = 0.0
        MPK = np.empty((R, S))
        for r in range(R):
            for s in range(S):
                MPK[r, s] = sk[r, s] * Y[r, s] / K[d, r, s]
                mM += MPK[r, s] * Y[r, s]
        mM = mM / V
        wts = np.empty((R, S)); dw = 0.0
        for r in range(R):
            for s in range(S):
                wts[r, s] = np.sqrt(MPK[r, s] / mM) * np.sqrt(dp[s])
                dw += Y[r, s] * wts[r, s]
        labinc = np.zeros(R); kinc = np.zeros(R)
        for r in range(R):
            for s in range(S):
                K[d, r, s] = (1 - DELTA) * K[d, r, s] + (SRATE * V) * Y[r, s] * wts[r, s] / dw
                labinc[r] += (1 - sk[r, s]) * Y[r, s]
                kinc[r] += sk[r, s] * Y[r, s]
        w = np.empty(R)
        for r in range(R):
            w[r] = labinc[r] / Lr[r]
        # gravity
        m = np.empty(N); O = np.empty(N)
        for r in range(R):
            m[r] = Yr[r]
            O[r] = openv[r] * (1.0 + 0.5 * np.tanh(surplus[r] / Yr[r])) * m[r]
        for k in range(W):
            Wm[d, k] = Wm[d, k] * np.exp(0.03 + 0.02 * zworld[d, k])
            m[R + k] = Wm[d, k]
            O[R + k] = openv[R + k] * m[R + k]
        sO = 0.0; sm = 0.0
        for i in range(N):
            sO += O[i]; sm += m[i]
        Tm = np.empty((N, N)); cs = np.empty(N)
        for i in range(N):
            for j in range(N):
                Tm[i, j] = m[i] ** 0.9 * m[j] ** 0.8 * distpow[i, j]
        for it in range(RAS_IT):
            for i in range(N):
                rs = 0.0
                for j in range(N):
                    rs += Tm[i, j]
                fc = O[i] / rs
                for j in range(N):
                    Tm[i, j] *= fc
            for j in range(N):
                cs[j] = 0.0
            for i in range(N):
                for j in range(N):
                    cs[j] += Tm[i, j]
            for j in range(N):
                cs[j] = m[j] * (sO / sm) / cs[j]
            for i in range(N):
                for j in range(N):
                    Tm[i, j] *= cs[j]
        EXn = 0.0
        nx = np.zeros(R)
        for r in range(R):
            for k in range(R, N):
                EXn += Tm[r, k]
                nx[r] += Tm[r, k] - Tm[k, r]
        # households
        Cn = 0.0; pnum = 0.0; Ntot = 0.0
        for r in range(R):
            Np = 2.5 * Lr[r]
            Ntot += Np
            rem = 0.1 * max(nx[r], 0.0)
            for h in range(H):
                inc = (wL[r, h] * labinc[r] + wK[r, h] * kinc[r]) * np.exp(0.05 * zhh[d, r, h] - 0.00125) \
                    + popw[r, h] * rem
                yc = inc / (popw[r, h] * Np) / P[d, r]
                Cn += mpc[h] * inc
                pnum += popw[r, h] * Np * (0.5 * (1 + np.tanh(0.5 * ((line - yc) / (0.1 * line)))))
        # migration
        Lrn = Lr.copy(); row = np.empty(R)
        for i in range(R):
            out = 0.0
            for j in range(R):
                e = w[j] / w[i] - 1
                row[j] = 0.01 * Lr[i] * (e if e > 0 else 0.0) ** 1.5 * gdist[i, j]
                out += row[j]
            sc = min(0.02 * Lr[i] / (out + 1e-12), 1.0)
            for j in range(R):
                fl = row[j] * sc
                Lrn[i] -= fl; Lrn[j] += fl
        for r in range(R):
            for s in range(S):
                L[d, r, s] = L[d, r, s] * (Lrn[r] / Lr[r]) * egrow
        # monthly
        gy = np.log(V / GDP[d]) / 12.0
        mn = Mn[d]; ir = IR[d]
        agr = np.zeros(R)
        for r in range(R):
            for s in range(S):
                agr[r] += Y[r, s] * agri[s]
            agr[r] = agr[r] / Yr[r]
        for k in range(MONTHS):
            mu = 0.006 + 0.002 * zmoney[d, k]
            mn = mn * np.exp(mu)
            pin = mu - gy - 0.5 * (ir - 0.004)
            lp = 0.0
            for r in range(R):
                lp += (Yr[r] / V) * np.log(P[d, r])
            Pn = np.exp(lp)
            for r in range(R):
                pir = pin + 0.05 * np.log(Pn / P[d, r]) + 0.004 * zprice[d, k, r] + 0.002 * agr[r] * zmon[d, r]
                P[d, r] = P[d, r] * np.exp(pir)
            ir = 0.9 * ir + 0.1 * (0.003 + 1.5 * pin)
        lp = 0.0
        for r in range(R):
            lp += (Yr[r] / V) * np.log(P[d, r])
        oV[d] = V; oPn[d] = np.exp(lp); oEX[d] = EXn; oPov[d] = pnum / Ntot; oC[d] = Cn
        for r in range(R):
            oYr[d, r] = Yr[r]
        C[d] = Cn; EX[d] = EXn; GDP[d] = V; Mn[d] = mn; IR[d] = ir

