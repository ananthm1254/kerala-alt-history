#!/usr/bin/env bash
# CPU benchmark matrix (Git Bash). Logs JSON lines to logs/runs.jsonl. Outputs (npz) go to C:\Users\anant\kerala-econ\bench-out.
export PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR='C:\Users\anant\kerala-econ\numba-cache'
B='C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\sim\kerala_sim\econ\research\bench\bench_ensemble.py'
L='C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\sim\kerala_sim\econ\research\bench\logs\runs.jsonl'
PY=/c/Users/anant/kerala-econ/venv-bench/Scripts/python.exe          # py3.14 + numpy 2.5.4 + numba 0.68
SIM=/c/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe   # sim venv (numpy 2.5.3)
cd /c/Users/anant/kerala-econ
r() { echo ">> $*" >&2; "$@" --log "$L"; }
# canon deterministic path (D=1, zero shocks)
for i in 1 2 3; do r $SIM "$B" run --backend numpy --D 1 --zero; done
r $SIM "$B" run --backend numpy --D 1 --zero --save canon_np64
r $PY "$B" run --backend numba --D 1 --zero --save canon_nb64
r $PY "$B" run --backend numpy --D 1
# numpy single process
for dt in f64 f32; do
  r $PY "$B" run --backend numpy --dtype $dt --D 100 --save np${dt}_100
  r $PY "$B" run --backend numpy --dtype $dt --D 1000 --save np${dt}_1000
done
for c in 64 256; do r $PY "$B" run --backend numpy --D 1000 --chunk $c; done
r $PY "$B" run --backend numpy --D 1000 --rng-threads 8
OPENBLAS_NUM_THREADS=1 r $PY "$B" run --backend numpy --D 1000
# numba
r $PY "$B" run --backend numba --D 1 --rng-threads 1
r $PY "$B" run --backend numba --D 100 --rng-threads 8
for th in 6 14 20; do r $PY "$B" run --backend numba --D 1000 --threads $th --rng-threads 8 --save nb64_1000_t$th; done
r $PY "$B" run --backend numba --D 1000 --threads 20 --rng-threads 1
r $PY "$B" run --backend numba --D 10000 --chunk 2000 --threads 20 --rng-threads 8
# multiprocessing (spawn), numpy f64 workers
for P in 4 8 12 14; do
  c=$(( ( (1000 + 2*P - 1) / (2*P) + 15 ) / 16 * 16 ))
  r $PY "$B" run --backend mp --procs $P --D 1000 --chunk $c --save mp${P}_1000
done
OPENBLAS_NUM_THREADS=1 r $PY "$B" run --backend mp --procs 14 --D 1000 --chunk 48
r $PY "$B" run --backend mp --procs 14 --D 10000 --chunk 368
r $PY "$B" run --backend mp --procs 14 --dtype f32 --D 10000 --chunk 368
# numpy single process, 10k draws (long)
r $PY "$B" run --backend numpy --dtype f32 --D 10000 --chunk 1000 --rng-threads 8
r $PY "$B" run --backend numpy --D 10000 --chunk 1000 --rng-threads 8
# micro benchmarks
r $PY "$B" spawnbench
r $PY "$B" iobench --src npf64_1000
r $PY "$B" compare --ref npf64_1000 npf32_1000 nb64_1000_t20 mp14_1000
r $PY "$B" compare --ref canon_np64 canon_nb64
echo CPU-DONE >&2
