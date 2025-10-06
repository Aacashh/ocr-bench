from ocr_bench.evaluation import recognition_metrics as m

def test_cer_basics():
    assert m.cer("abc", "abc") == 0
    assert m.cer("kitten", "sitting") > 0