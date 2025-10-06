import os

def prefer_gpu() -> bool:
    # Read from env or default False
    v = os.getenv("OCR_BENCH_USE_GPU", "0").lower()
    return v in {"1", "true", "yes"}

try:
    import torch  # type: ignore
except Exception:
    torch = None

def detect_device(prefer: bool | None = None) -> str:
    p = prefer if prefer is not None else prefer_gpu()
    if p and torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available():
        return "cuda"
    return "cpu"