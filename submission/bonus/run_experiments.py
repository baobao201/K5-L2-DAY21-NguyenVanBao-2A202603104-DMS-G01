"""Run reproducible experiments for Bonus Option A (Geometry) & Option B (Temporal).

Evaluates:
1. Seeded synthetic benchmark (valid + fault cases) -> per-rule Precision / Recall / F1.
2. Official public fixtures (clean vs corrupt) from K5-Track2-Day21-DMS (if supplied).
3. Real Group G01 exports: Round 1 (before) vs Round 2 (after) via `dms_lab.student_extensions.run`.

Usage (from the G01 repo root):
    python -m submission.bonus.run_experiments --dms-repo . --out reports/bonus
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dms_lab.config import DEFAULT_CONFIG, load_config
from dms_lab.normalize import run_normalize
from dms_lab.student_extensions.protocol import ExtensionContext

from submission.bonus.geometry_checker import EXTENSION as GEO_EXT
from submission.bonus.temporal_checker import EXTENSION as TMP_EXT
from submission.bonus.test_extensions import _make_clean_face, _make_states

CFG = load_config(DEFAULT_CONFIG)


def _prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if (tp + fp) else 1.0
    r = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4)}


def benchmark_geometry() -> dict:
    """20-case benchmark: 10 valid edge cases + 10 seeded geometry faults (incl. subtle FN case)."""
    cases: list[tuple[str, bool, str, list[dict], list[dict]]] = []

    # 10 VALID cases (expected_flag=False)
    for tag, kw in [
        ("valid_open_1x", {"scale": 1.0}),
        ("valid_open_0.5x", {"scale": 0.5}),
        ("valid_open_2.5x", {"scale": 2.5}),
        ("valid_closed_eyes_T06", {"eyes_closed": True}),
        ("valid_closed_lips_T06", {"lips_closed": True}),
        ("valid_both_closed_T06", {"eyes_closed": True, "lips_closed": True}),
        ("valid_offset_face", {"offset": (120.0, 50.0)}),
    ]:
        f, l = _make_clean_face(**kw)
        cases.append((tag, False, "", f, l))

    # Valid mask occlusion (22 outside)
    f, l = _make_clean_face()
    for pid in [12, 13, *range(30, 50)]:
        l[pid]["visibility"], l[pid]["visibility_reason"], l[pid]["x"], l[pid]["y"] = "outside", "mask", "", ""
    cases.append(("valid_mask_22_outside", False, "", f, l))

    # Valid sunglasses (16 outside)
    f, l = _make_clean_face()
    for pid in range(14, 30):
        l[pid]["visibility"], l[pid]["visibility_reason"], l[pid]["x"], l[pid]["y"] = "outside", "sunglasses", "", ""
    cases.append(("valid_sunglasses_16_outside", False, "", f, l))

    # Valid hand occlusion (occluded points still inside box)
    f, l = _make_clean_face()
    for pid in range(14, 22):
        l[pid]["visibility"], l[pid]["visibility_reason"] = "occluded", "hand"
    cases.append(("valid_hand_8_occluded", False, "", f, l))

    # 10 FAULT cases (expected_flag=True)
    # 1. T07 eye bowtie swap p16<->p20
    f, l = _make_clean_face()
    l[16]["x"], l[16]["y"], l[20]["x"], l[20]["y"] = l[20]["x"], l[20]["y"], l[16]["x"], l[16]["y"]
    cases.append(("fault_eye_swap_p16_p20", True, "X_GEO_SELF_INTERSECT", f, l))

    # 2. T07 right eye swap p23<->p25 (crossing)
    f, l = _make_clean_face()
    l[23]["x"], l[23]["y"], l[25]["x"], l[25]["y"] = l[25]["x"], l[25]["y"], l[23]["x"], l[23]["y"]
    cases.append(("fault_eye_swap_p23_p25", True, "X_GEO_SELF_INTERSECT", f, l))

    # 3. Outer lip crossing p32<->p39
    f, l = _make_clean_face()
    l[32]["x"], l[32]["y"], l[39]["x"], l[39]["y"] = l[39]["x"], l[39]["y"], l[32]["x"], l[32]["y"]
    cases.append(("fault_outer_lip_cross", True, "X_GEO_SELF_INTERSECT", f, l))

    # 4. Inner lip crossing p43<->p48
    f, l = _make_clean_face()
    l[43]["x"], l[43]["y"], l[48]["x"], l[48]["y"] = l[48]["x"], l[48]["y"], l[43]["x"], l[43]["y"]
    cases.append(("fault_inner_lip_cross", True, "X_GEO_SELF_INTERSECT", f, l))

    # 5. T08 inner lip above outer lip (1x)
    f, l = _make_clean_face()
    l[44]["y"] = "304.0"
    cases.append(("fault_inner_above_outer_1x", True, "X_GEO_INNER_OUTSIDE_OUTER", f, l))

    # 6. T08 inner lip below outer lip (0.5x scale)
    f, l = _make_clean_face(scale=0.5)
    l[48]["y"] = str(float(l[39]["y"]) + 4.0)
    cases.append(("fault_inner_below_outer_0.5x", True, "X_GEO_INNER_OUTSIDE_OUTER", f, l))

    # 7. Eyebrow order reversal p1<->p3
    f, l = _make_clean_face()
    l[1]["x"], l[3]["x"] = l[3]["x"], l[1]["x"]
    cases.append(("fault_brow_reversal", True, "X_GEO_ORDER_REVERSAL", f, l))

    # 8. Nose vertical inversion p10<->p13
    f, l = _make_clean_face()
    l[10]["y"], l[13]["y"] = l[13]["y"], l[10]["y"]
    cases.append(("fault_nose_inverted", True, "X_GEO_ORDER_REVERSAL", f, l))

    # 9. Left/right eye swapped (anatomical vs image-space bug)
    f, l = _make_clean_face()
    for k in range(8):
        l[14 + k]["x"], l[22 + k]["x"] = l[22 + k]["x"], l[14 + k]["x"]
    cases.append(("fault_lr_eye_swap", True, "X_GEO_ORDER_REVERSAL", f, l))

    # 10. Visible point dragged far outside face box
    f, l = _make_clean_face()
    l[0]["x"], l[0]["y"] = "160.0", "220.0"
    cases.append(("fault_visible_outside_box", True, "X_GEO_VISIBLE_OUTSIDE_BOX", f, l))

    # 11. Subtle realistic FN boundary case: closed-eye collinear swap p15<->p17 (zero vertical height -> no proper crossing)
    f, l = _make_clean_face(eyes_closed=True)
    l[15]["x"], l[17]["x"] = l[17]["x"], l[15]["x"]
    cases.append(("fault_collinear_closed_eye_swap", True, "X_GEO_SELF_INTERSECT", f, l))

    t0 = time.perf_counter()
    tp = fp = fn = tn = 0
    details = []
    for name, expected, exp_rule, f, l in cases:
        out = GEO_EXT.run(ExtensionContext(ROOT, CFG, [], l, f, []))
        got_rules = sorted({i.rule_id for i in out})
        hit = (exp_rule in got_rules) if expected else bool(got_rules)
        if expected and hit:
            tp += 1
            verdict = "TP"
        elif expected and not hit:
            fn += 1
            verdict = "FN"
        elif not expected and hit:
            fp += 1
            verdict = "FP"
        else:
            tn += 1
            verdict = "TN"
        details.append({"case": name, "expected": expected, "expected_rule": exp_rule, "got_rules": got_rules, "verdict": verdict})
    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {"total_cases": len(cases), "tn": tn, **_prf(tp, fp, fn), "elapsed_ms": round(elapsed_ms, 3), "details": details}


def benchmark_temporal() -> dict:
    """16-case benchmark: 8 valid temporal patterns + 8 seeded faults (incl. 1 realistic FP case)."""
    cases: list[tuple[str, bool, str, list[dict]]] = []

    # 8 VALID cases
    cases.append(("valid_steady_open", False, "", _make_states(120)))
    cases.append(("valid_normal_blink_4f", False, "", _make_states(80, spans=[
        (20, 21, "eye_left", "half"), (20, 21, "eye_right", "half"), (20, 21, "eye", "half"),
        (22, 25, "eye_left", "closed"), (22, 25, "eye_right", "closed"), (22, 25, "eye", "closed"), (22, 25, "gaze", "unknown"),
        (26, 27, "eye_left", "half"), (26, 27, "eye_right", "half"), (26, 27, "eye", "half"),
    ])))
    cases.append(("valid_1f_monotonic_half", False, "", _make_states(80, spans=[
        (20, 20, "eye_left", "half"), (20, 20, "eye_right", "half"), (20, 20, "eye", "half"),
        (21, 36, "eye_left", "closed"), (21, 36, "eye_right", "closed"), (21, 36, "eye", "closed"), (21, 36, "gaze", "unknown"),
    ])))
    cases.append(("valid_droop_half_19f", False, "", _make_states(80, spans=[
        (20, 38, "eye_left", "half"), (20, 38, "eye_right", "half"), (20, 38, "eye", "half"),
    ])))
    cases.append(("valid_confirmed_yawn_30f", False, "", _make_states(100, spans=[(20, 49, "mouth", "yawn"), (20, 49, "yawn_event", "true")])))
    cases.append(("valid_partial_end_15f", False, "", _make_states(80, spans=[
        (65, 79, "eye_left", "closed"), (65, 79, "eye_right", "closed"), (65, 79, "eye", "closed"), (65, 79, "gaze", "unknown"),
    ])))
    cases.append(("valid_unknown_gap_no_bridge", False, "", _make_states(80, spans=[
        (10, 19, "eye_left", "closed"), (10, 19, "eye_right", "closed"), (10, 19, "eye", "closed"), (10, 19, "gaze", "unknown"),
        (20, 20, "eye_left", "unknown"), (20, 20, "eye_right", "unknown"), (20, 20, "eye", "unknown"), (20, 20, "gaze", "unknown"),
        (21, 30, "eye_left", "closed"), (21, 30, "eye_right", "closed"), (21, 30, "eye", "closed"), (21, 30, "gaze", "unknown"),
    ])))
    # Realistic FP edge case: intentional 2-frame rapid mirror glance (A->B->A)
    cases.append(("valid_fast_mirror_glance_2f", False, "", _make_states(60, spans=[(25, 26, "gaze", "mirror")])))

    # 8 FAULT / REVIEW-PRIORITY cases
    cases.append(("fault_1f_gaze_flicker", True, "X_TMP_FLICKER", _make_states(60, spans=[(30, 30, "gaze", "phone")])))
    cases.append(("fault_2f_head_flicker", True, "X_TMP_FLICKER", _make_states(60, spans=[(20, 21, "head", "left")])))
    cases.append(("fault_broken_eyes_closed_1f", True, "X_TMP_BROKEN_EVENT", _make_states(80, spans=[
        (10, 19, "eye_left", "closed"), (10, 19, "eye_right", "closed"), (10, 19, "eye", "closed"), (10, 19, "gaze", "unknown"),
        (21, 30, "eye_left", "closed"), (21, 30, "eye_right", "closed"), (21, 30, "eye", "closed"), (21, 30, "gaze", "unknown"),
    ])))
    cases.append(("fault_broken_yawn_2f", True, "X_TMP_BROKEN_EVENT", _make_states(100, spans=[
        (10, 24, "mouth", "yawn"), (27, 45, "mouth", "yawn"),
    ])))
    cases.append(("fault_near_thr_eyes_15f", True, "X_TMP_NEAR_THRESHOLD", _make_states(80, spans=[
        (15, 29, "eye_left", "closed"), (15, 29, "eye_right", "closed"), (15, 29, "eye", "closed"), (15, 29, "gaze", "unknown"),
    ])))
    cases.append(("fault_near_thr_yawn_29f", True, "X_TMP_NEAR_THRESHOLD", _make_states(100, spans=[(20, 48, "mouth", "yawn")])))
    cases.append(("fault_long_half_drift_171f", True, "X_TMP_LONG_HALF_EYE", _make_states(220, spans=[
        (20, 190, "eye_left", "half"), (20, 190, "eye_right", "half"), (20, 190, "eye", "half"),
    ])))
    cases.append(("fault_gaze_road_while_closed", True, "X_TMP_GAZE_WHILE_CLOSED", _make_states(60, spans=[
        (18, 33, "eye_left", "closed"), (18, 33, "eye_right", "closed"), (18, 33, "eye", "closed"),
    ])))

    t0 = time.perf_counter()
    tp = fp = fn = tn = 0
    details = []
    for name, expected, exp_rule, st in cases:
        out = TMP_EXT.run(ExtensionContext(ROOT, CFG, st, [], [], []))
        got_rules = sorted({i.rule_id for i in out})
        hit = (exp_rule in got_rules) if expected else bool(got_rules)
        if expected and hit:
            tp += 1
            verdict = "TP"
        elif expected and not hit:
            fn += 1
            verdict = "FN"
        elif not expected and hit:
            fp += 1
            verdict = "FP"
        else:
            tn += 1
            verdict = "TN"
        details.append({"case": name, "expected": expected, "expected_rule": exp_rule, "got_rules": got_rules, "verdict": verdict})
    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {"total_cases": len(cases), "tn": tn, **_prf(tp, fp, fn), "elapsed_ms": round(elapsed_ms, 3), "details": details}


def _run_cli_ext(module: str, work_dir: Path, out_dir: Path, dms_repo: Path) -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join((str(dms_repo.resolve()), str(ROOT)))
    cmd = [sys.executable, "-m", "dms_lab.student_extensions.run", "--module", module,
           "--config", str(dms_repo / "config" / "lab.yaml"),
           "--input", str(work_dir), "--out", str(out_dir)]
    subprocess.run(cmd, env=env, check=True, capture_output=True, text=True)
    return json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dms-repo", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().with_name("results"))
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    geo_bench = benchmark_geometry()
    tmp_bench = benchmark_temporal()

    real_results: dict = {}
    before = ROOT / "submission/exports/before"
    after = ROOT / "submission/exports/after"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # Match the original benchmark: reuse unchanged c2 inputs as controls
        # for this comparison only, not as official After exports.
        for label, files in [
            ("g01_before", [
                before / "day21-g01-state-g01-c1.zip",
                before / "day21-g01-state-g01-c2.zip",
                before / "day21-g01-state-g01-c3.zip",
                before / "day21-g01-landmark-g01-c2.zip",
            ]),
            ("g01_after", [
                after / "day21-g01-state-g01-c1.zip",
                before / "day21-g01-state-g01-c2.zip",
                after / "day21-g01-state-g01-c3.zip",
                before / "day21-g01-landmark-g01-c2.zip",
            ]),
        ]:
            exp_dir = tmp / f"exp_{label}"
            work_dir = tmp / f"work_{label}"
            exp_dir.mkdir()
            for f in files:
                shutil.copy2(f, exp_dir / f.name)
            run_normalize(exp_dir, work_dir, CFG, manifest_dir=ROOT / "submission/manifest")
            gs = _run_cli_ext("submission.bonus.geometry_checker", work_dir, out / f"{label}_geo", args.dms_repo)
            ts = _run_cli_ext("submission.bonus.temporal_checker", work_dir, out / f"{label}_tmp", args.dms_repo)
            real_results[label] = {
                "geometry": {"flags_total": gs["flags_total"], "by_rule": gs["by_rule"], "by_clip": gs["by_clip"]},
                "temporal": {"flags_total": ts["flags_total"], "by_rule": ts["by_rule"], "by_clip": ts["by_clip"]},
            }

        # Public fixtures (clean vs corrupt)
        fx_root = args.dms_repo / "fixtures" / "public"
        if fx_root.exists():
            fx_res = {}
            for kind in ("clean", "corrupt"):
                wd = tmp / f"work_fx_{kind}"
                run_normalize(fx_root / kind, wd, CFG, manifest_dir=fx_root / "manifest")
                gs = _run_cli_ext("submission.bonus.geometry_checker", wd, tmp / f"out_fx_{kind}_geo", args.dms_repo)
                ts = _run_cli_ext("submission.bonus.temporal_checker", wd, tmp / f"out_fx_{kind}_tmp", args.dms_repo)
                fx_res[kind] = {
                    "geometry": {"flags_total": gs["flags_total"], "by_rule": gs["by_rule"]},
                    "temporal": {"flags_total": ts["flags_total"], "by_rule": ts["by_rule"]},
                }
            real_results["fixtures_public"] = fx_res

    report = {
        "benchmark_geometry": geo_bench,
        "benchmark_temporal": tmp_bench,
        "real_and_fixture_runs": real_results,
    }
    (out / "experiment_summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "geo": {k: geo_bench[k] for k in ("total_cases", "tp", "fp", "fn", "tn", "precision", "recall", "f1", "elapsed_ms")},
        "tmp": {k: tmp_bench[k] for k in ("total_cases", "tp", "fp", "fn", "tn", "precision", "recall", "f1", "elapsed_ms")},
        "runs": real_results,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
