from ocr_bench.cache.disk_cache import DiskCache

def test_cache_set_get(tmp_path):
    c = DiskCache(str(tmp_path))
    key = "abc"
    val = {"ok": 1}
    c.set(key, val)
    assert c.get(key) == val