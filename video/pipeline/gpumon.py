"""Peak GPU memory (whole device, all processes, via NVML) during a block of work.

    with GpuMonitor("comfyui") as m: ...
    print(m.peak_mib)
"""
from __future__ import annotations

import threading
import time

try:
    import pynvml
except ImportError:  # nvidia-ml-py not installed
    pynvml = None


class GpuMonitor:
    def __init__(self, label: str = "", interval: float = 0.1):
        self.label, self.interval = label, interval
        self.peak_mib = 0.0
        self.baseline_mib = 0.0
        self.seconds = 0.0
        self._stop = threading.Event()

    def _used(self) -> float:
        return pynvml.nvmlDeviceGetMemoryInfo(self._h).used / 2**20

    def _run(self):
        while not self._stop.is_set():
            self.peak_mib = max(self.peak_mib, self._used())
            time.sleep(self.interval)

    def __enter__(self):
        self._t0 = time.time()
        if pynvml:
            pynvml.nvmlInit()
            self._h = pynvml.nvmlDeviceGetHandleByIndex(0)
            self.baseline_mib = self._used()
            self._th = threading.Thread(target=self._run, daemon=True)
            self._th.start()
        return self

    def __exit__(self, *exc):
        self.seconds = time.time() - self._t0
        if pynvml:
            self._stop.set()
            self._th.join()
            pynvml.nvmlShutdown()
        return False

    def summary(self) -> dict:
        return {"step": self.label, "seconds": round(self.seconds, 1),
                "gpu_peak_mib": round(self.peak_mib), "gpu_baseline_mib": round(self.baseline_mib)}
