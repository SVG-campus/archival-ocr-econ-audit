import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "code"))
from ocr_audit import audit_table, check_econ_invariants

def test_catches_zero_vs_O():
    g = [{"state":"NY","year":"1968","min_wage":"1.60"},{"state":"ME","year":"1968","min_wage":"1.40"}]
    p = [{"state":"NY","year":"1968","min_wage":"1.60"},{"state":"ME","year":"1968","min_wage":"1.4O"}]
    res = audit_table(g, p)
    assert res["exact_cell_acc"] == 5/6 or abs(res["exact_cell_acc"] - 0.8333) < 1e-3
    assert len(check_econ_invariants(p)) == 1

def test_perfect_match():
    g = [{"state":"CA","year":"1974","min_wage":"2.00"}]
    res = audit_table(g, g)
    assert res["exact_cell_acc"] == 1.0 and res["numeric_acc_within_tol"] == 1.0 and res["cer"] == 0.0
    assert check_econ_invariants(g) == []
