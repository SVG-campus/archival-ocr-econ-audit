import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "code"))
from ocr_audit import audit_table, check_econ_invariants, validate_gold_template
from benchmark_extractors import run_benchmark

def test_catches_zero_vs_O():
    g = [{"state": "NY", "year": "1968", "min_wage": "1.60"}, {"state": "ME", "year": "1968", "min_wage": "1.40"}]
    p = [{"state": "NY", "year": "1968", "min_wage": "1.60"}, {"state": "ME", "year": "1968", "min_wage": "1.4O"}]
    res = audit_table(g, p)
    assert abs(res["exact_cell_acc"] - round(5/6, 4)) < 1e-4
    assert res["confusion_counts"].get("0->O (glyph_confusion)") == 1
    assert len(check_econ_invariants(p)) == 1

def test_perfect_match():
    g = [{"state": "CA", "year": "1974", "min_wage": "2.00"}]
    res = audit_table(g, g)
    assert res["exact_cell_acc"] == 1.0 and res["numeric_acc_within_tol"] == 1.0 and res["cer"] == 0.0
    assert check_econ_invariants(g) == []

def test_skips_illegible_marker():
    g = [{"state": "MA", "year": "1939", "min_wage": "[?]"}, {"state": "NY", "year": "1939", "min_wage": "0.35"}]
    p = [{"state": "MA", "year": "1939", "min_wage": "0.99"}, {"state": "NY", "year": "1939", "min_wage": "0.35"}]
    res = audit_table(g, p, skip_illegible=True)
    assert res["illegible_skipped"] == 1
    assert res["exact_cell_acc"] == 1.0

def test_duplicate_row_invariant_flagged():
    rows = [
        {"state": "NY", "year": "1948", "min_wage": "0.65", "occupation_or_coverage": "Retail"},
        {"state": "NY", "year": "1948", "min_wage": "0.65", "occupation_or_coverage": "Retail"},
    ]
    flags = check_econ_invariants(rows)
    assert any("duplicate key" in f for f in flags)

def test_row_mismatch_f1():
    g = [{"state": "NJ", "year": "1968", "min_wage": "1.40"}, {"state": "PA", "year": "1968", "min_wage": "1.15"}]
    p = [{"state": "NJ", "year": "1968", "min_wage": "1.40"}]
    res = audit_table(g, p)
    assert abs(res["row_alignment_f1"] - round(2/3, 4)) < 1e-4

def test_template_refuses_empty_benchmark():
    import tempfile
    with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).resolve().parent) as td:
        gold_file = pathlib.Path(td) / "gold.json"
        out_file = pathlib.Path(td) / "out.json"
        gold_file.write_text(json.dumps({"rows": [{"source_doc": "", "page": "", "state": "", "year": "", "min_wage": ""}]}))
        rep = run_benchmark(gold_file, {}, out_file)
        assert rep["status"] == "AWAITING_HUMAN_GOLD_TRANSCRIPTION"
        assert not rep["validation"]["ready_for_benchmark"]
