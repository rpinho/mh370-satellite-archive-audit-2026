"""Pre-unblinding calibration runner: >=6,000 synthetic null & planted-injection trials."""
from __future__ import annotations
import json
from pathlib import Path

from .model_a_thermal import calibrate_model_a
from .model_b_physics import calibrate_model_b
from .model_c_pleiades import calibrate_model_c


def run_all_calibrations(out_path: Path | None = None) -> dict:
    res_a = calibrate_model_a(n_null=1000, n_inj=1000, seed=20140308)
    res_b = calibrate_model_b(n_null=1000, n_inj=1000, seed=20140309)
    res_c = calibrate_model_c(n_null=1000, n_inj=1000, seed=20140310)
    total_trials = (
        res_a["n_null"] + res_a["n_inj"]
        + res_b["n_null"] + res_b["n_inj"]
        + res_c["n_null"] + res_c["n_inj"]
    )
    summary = {
        "total_trials": total_trials,
        "model_a": res_a,
        "model_b": res_b,
        "model_c": res_c,
        "gates_passed": bool(
            res_a["fpr"] <= 0.01 and res_a["tpr"] >= 0.90
            and res_b["fpr_thermal"] <= 0.01 and res_b["tpr_thermal"] >= 0.90
            and res_b["fpr_optical"] <= 0.01 and res_b["tpr_optical"] >= 0.90
            and res_c["fpr_csr"] <= 0.01 and res_c["tpr_localized_field"] >= 0.90
        ),
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "results" / "calibration_pre_unblind.json"
    summary = run_all_calibrations(out)
    print(json.dumps(summary, indent=2))
    assert summary["gates_passed"], "Calibration gates FAILED!"
