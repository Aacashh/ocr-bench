from rapidfuzz.distance import Levenshtein

def cer(ref: str, hyp: str) -> float:
    ref = ref or ""
    hyp = hyp or ""
    if not ref:
        return 0.0 if not hyp else 1.0
    return Levenshtein.distance(ref, hyp) / max(1, len(ref))

def wer(ref: str, hyp: str) -> float:
    r = (ref or "").split()
    h = (hyp or "").split()
    return Levenshtein.distance(r, h) / max(1, len(r))

def ned(ref: str, hyp: str) -> float:
    return cer(ref, hyp)