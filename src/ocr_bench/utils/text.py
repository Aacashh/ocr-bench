import unicodedata

def normalize_text(s: str, form: str = "NFKC") -> str:
    return unicodedata.normalize(form, s)