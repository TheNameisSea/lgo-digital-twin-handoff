"""Rebuild summary.csv from the per-run test JSONs in results/test/.

    python make_summary.py
"""
import csv
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {"lgo": "LGO-GDON", "lgo_ginot": "LGO-GINOT", "lgo_gino": "LGO-GINO",
         "deeponet": "DeepONet", "ginot": "GINOT", "gino": "GINO",
         "transolver": "Transolver"}


def row(model, run, split, d):
    m, z = d["mean"], d.get("mean_zones", {})
    c = d.get("mean_comfort", {}).get("ashrae_seated", {})
    return {
        "model": model, "run": run, "test_split": split, "n_cases": len(d["cases"]),
        "velocity_R2": m["vel_r2"], "velocity_relL2": m["vel_relL2"],
        "velocity_MAE_m_s": m["vel_mae"], "T_MAE_K": m["temp_mae"], "T_R2": m["temp_r2"],
        "near_jet_velocity_R2": z.get("near_jet", {}).get("vel_r2"),
        "far_field_velocity_R2": z.get("far_field", {}).get("vel_r2"),
        "ashrae_seated_velocity_rho": c.get("vel_rho"),
    }


rows = []
for f in sorted(glob.glob(os.path.join(HERE, "test", "final*_*test.json"))):
    d = json.load(open(f))
    run = os.path.basename(d["run"].rstrip("/"))
    arch = run.split("_", 1)[1].rsplit("_lr", 1)[0]
    split = "gap-0.30" if run.startswith("final30") else "gap-0.58"
    rows.append(row(NAMES[arch], run, split, d))
for split, f in (("gap-0.30", "nulls_gap_test.json"), ("gap-0.58", "nulls_gap58_test.json")):
    d = json.load(open(os.path.join(HERE, "test", f)))
    rows.append(row("null: training-set mean", "-", split, d["mean"]))
    rows.append(row("null: nearest-layout retrieval", "-", split, d["retrieval"]))

rows.sort(key=lambda r: (r["test_split"], -(r["velocity_R2"] or -9)))
with open(os.path.join(HERE, "summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    for r in rows:
        w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})
print(f"wrote summary.csv ({len(rows)} rows)")
