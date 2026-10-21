#!/usr/bin/env bash
# GPU benchmark matrix: torch worker in the video venv (py3.11, torch 2.11+cu128). Aborts if any process holds VRAM.
export PYTHONDONTWRITEBYTECODE=1
B='C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\sim\kerala_sim\econ\research\bench\bench_ensemble.py'
L='C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\sim\kerala_sim\econ\research\bench\logs\runs.jsonl'
TV=/c/Users/anant/kerala-video/.venv/Scripts/python.exe
PY=/c/Users/anant/kerala-econ/venv-bench/Scripts/python.exe
cd /c/Users/anant/kerala-econ
guard() {
  used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
  procs=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
  if [ "$used" -gt 300 ] || [ "$procs" -gt 0 ]; then echo "GPU busy (used=${used}MiB procs=$procs) - abort" >&2; exit 1; fi
}
r() { guard; echo ">> $*" >&2; "$@" --log "$L"; }
r $TV "$B" torchrng --D 1000
for dt in f32 f64; do
  r $TV "$B" run --backend torch --dtype $dt --D 1 --rng-threads 8
  r $TV "$B" run --backend torch --dtype $dt --D 100 --rng-threads 8 --save torch${dt}_100
  r $TV "$B" run --backend torch --dtype $dt --D 1000 --rng-threads 8 --save torch${dt}_1000
done
r $TV "$B" run --backend torch --dtype f32 --D 1000 --zero
r $TV "$B" run --backend torch --dtype f32 --D 10000 --chunk 5000 --rng-threads 8
r $TV "$B" run --backend torch --dtype f32 --D 10000 --chunk 10000 --rng-threads 8 --zero
r $TV "$B" run --backend torch --dtype f64 --D 10000 --chunk 2500 --rng-threads 8
r $TV "$B" run --backend torch --dtype f64 --D 1 --zero --save canon_torch64
r $TV "$B" run --backend torch --dtype f64 --D 1000 --device cpu --rng-threads 8 --save torchcpu64_1000
r $PY "$B" compare --ref npf64_1000 torchf32_1000 torchf64_1000 torchcpu64_1000
r $PY "$B" compare --ref canon_np64 canon_torch64
echo GPU-DONE >&2
