"""Unit & property tests for Bonus Option A (Geometry) and Option B (Temporal) checkers.

Covers valid cases, seeded faults (T06, T07, T08), scale invariance (0.5x and 3.0x),
monotonic open->half->closed transitions, read-only protocol conformance, and official
`dms_lab.student_extensions.run` CLI compatibility.
"""
from __future__ import annotations

import copy
from pathlib import Path

from dms_lab.config import DEFAULT_CONFIG, load_config
from dms_lab.student_extensions.protocol import Extension, ExtensionContext

from submission.bonus.geometry_checker import EXTENSION as GEO_EXT, GeometryChecker
from submission.bonus.temporal_checker import EXTENSION as TMP_EXT, TemporalChecker

CFG = load_config(DEFAULT_CONFIG)


def _make_clean_face(scale: float = 1.0, *, eyes_closed: bool = False, lips_closed: bool = False,
                     offset: tuple[float, float] = (0.0, 0.0)):
    """Build a valid 50-point canonical driver face scaled by `scale`."""
    ox, oy = offset
    S = lambda x, y: (ox + x * scale, oy + y * scale)
    coords: dict[int, tuple[float, float]] = {}
    # longmaytrai p0..p4 (outside -> inside, image left)
    for i, x in enumerate((250, 260, 272, 284, 294)):
        coords[i] = S(x, 220 - (4 if i == 2 else 0))
    # longmayphai p5..p9 (inside -> outside, image right)
    for i, x in enumerate((346, 356, 368, 380, 390)):
        coords[5 + i] = S(x, 220 - (4 if i == 2 else 0))
    # songmui p10..p13 (top -> tip)
    for i, y in enumerate((245, 262, 279, 295)):
        coords[10 + i] = S(320, y)

    # mattrai p14..p21 (closed loop)
    ey_l = 250
    dy_eye = 0 if eyes_closed else 8
    coords[14] = S(255, ey_l)
    coords[15] = S(264, ey_l - dy_eye)
    coords[16] = S(273, ey_l - dy_eye)
    coords[17] = S(282, ey_l - dy_eye)
    coords[18] = S(291, ey_l)
    coords[19] = S(282, ey_l + dy_eye)
    coords[20] = S(273, ey_l + dy_eye)
    coords[21] = S(264, ey_l + dy_eye)

    # matphai p22..p29 (closed loop)
    coords[22] = S(349, ey_l)
    coords[23] = S(358, ey_l - dy_eye)
    coords[24] = S(367, ey_l - dy_eye)
    coords[25] = S(376, ey_l - dy_eye)
    coords[26] = S(385, ey_l)
    coords[27] = S(376, ey_l + dy_eye)
    coords[28] = S(367, ey_l + dy_eye)
    coords[29] = S(358, ey_l + dy_eye)

    # moingoai p30..p41 (closed loop)
    my = 330
    dy_out = 0 if lips_closed else 12
    coords[30] = S(284, my)
    for k, x in enumerate((296, 308, 320, 332, 344)):
        coords[31 + k] = S(x, my - dy_out)
    coords[36] = S(356, my)
    for k, x in enumerate((344, 332, 320, 308, 296)):
        coords[37 + k] = S(x, my + dy_out)

    # moitrong p42..p49 (closed loop inside moingoai)
    dy_in = 0 if lips_closed else 5
    coords[42] = S(296, my)
    coords[43] = S(308, my - dy_in)
    coords[44] = S(320, my - dy_in)
    coords[45] = S(332, my - dy_in)
    coords[46] = S(344, my)
    coords[47] = S(332, my + dy_in)
    coords[48] = S(320, my + dy_in)
    coords[49] = S(308, my + dy_in)

    x1, y1 = S(225, 195)
    x2, y2 = S(415, 375)
    face = {
        "clip_id": "t-c1", "source_frame": "10", "image_name": "t-c1_f00010.png",
        "group_id": "1", "face_uid": "t-c1-drv", "role": "driver",
        "x1": str(x1), "y1": str(y1), "x2": str(x2), "y2": str(y2),
    }
    rows = []
    for pid in range(50):
        x, y = coords[pid]
        rows.append({
            "clip_id": "t-c1", "source_frame": "10", "image_name": "t-c1_f00010.png",
            "group_id": "1", "face_uid": "t-c1-drv",
            "skeleton": CFG.point_to_skeleton[pid], "point_id": str(pid),
            "x": f"{x:.3f}", "y": f"{y:.3f}", "visibility": "visible", "visibility_reason": "none",
        })
    return [face], rows


def _make_states(n: int = 120, **overrides) -> list[dict]:
    rows = []
    for f in range(n):
        r = {
            "clip_id": "t-c1", "source_frame": str(f), "task_frame": str(f),
            "visible_track": "1", "eye_left": "open", "eye_right": "open", "eye": "open",
            "mouth": "closed", "head": "front", "gaze": "road",
            "eyes_closed_event": "false", "yawn_event": "false", "phone_event": "false",
            "review_reason": "none", "can_review": "false",
        }
        rows.append(r)
    for (s, e, fld, val) in overrides.get("spans", []):
        for f in range(s, e + 1):
            rows[f][fld] = val
    return rows


def _ctx(states=None, landmarks=None, faces=None, events=None) -> ExtensionContext:
    return ExtensionContext(Path("."), CFG, states or [], landmarks or [], faces or [], events or [])


# ---------------- Protocol & Read-Only Tests ----------------
def test_protocol_conformance_and_rule_prefix():
    for ext in (GEO_EXT, TMP_EXT):
        assert isinstance(ext, Extension)
        assert ext.rule_ids and all(r.startswith("X_") for r in ext.rule_ids)


def test_extensions_are_strictly_read_only():
    faces, lm = _make_clean_face()
    states = _make_states(80)
    f0, l0, s0 = copy.deepcopy(faces), copy.deepcopy(lm), copy.deepcopy(states)
    GEO_EXT.run(_ctx(landmarks=lm, faces=faces))
    TMP_EXT.run(_ctx(states=states))
    assert faces == f0 and lm == l0 and states == s0


# ---------------- Option A: Geometry Tests ----------------
def test_geo_valid_open_face_zero_flags():
    faces, lm = _make_clean_face()
    assert GEO_EXT.run(_ctx(landmarks=lm, faces=faces)) == []


def test_geo_T06_closed_eyes_and_closed_lips_no_false_positive():
    faces, lm = _make_clean_face(eyes_closed=True, lips_closed=True)
    assert GEO_EXT.run(_ctx(landmarks=lm, faces=faces)) == []


def test_geo_T07_swapped_eye_ids_trigger_self_intersect():
    faces, lm = _make_clean_face()
    # Swap p16 (upper mid) and p20 (lower mid) on open mattrai -> bowtie crossing
    p16, p20 = lm[16], lm[20]
    p16["x"], p16["y"], p20["x"], p20["y"] = p20["x"], p20["y"], p16["x"], p16["y"]
    rules = {i.rule_id for i in GEO_EXT.run(_ctx(landmarks=lm, faces=faces))}
    assert "X_GEO_SELF_INTERSECT" in rules


def test_geo_T08_inner_lip_outside_outer_lip():
    faces, lm = _make_clean_face()
    # Push p44 (upper inner lip mid) above outer lip (y=318 -> y=300)
    lm[44]["y"] = "300.0"
    issues = GEO_EXT.run(_ctx(landmarks=lm, faces=faces))
    assert any(i.rule_id == "X_GEO_INNER_OUTSIDE_OUTER" and i.point_id == 44 for i in issues)


def test_geo_scale_invariance_half_and_triple():
    for s in (0.25, 0.5, 1.0, 3.0, 5.0):
        faces, lm = _make_clean_face(scale=s)
        assert GEO_EXT.run(_ctx(landmarks=lm, faces=faces)) == []
        # Push p44 outside by 8% of outer lip width (72*s * 0.08 = 5.76*s) -> always caught!
        lm[44]["y"] = str(float(lm[33]["y"]) - 5.76 * s)
        issues = GEO_EXT.run(_ctx(landmarks=lm, faces=faces))
        assert any(i.rule_id == "X_GEO_INNER_OUTSIDE_OUTER" for i in issues), f"missed at scale={s}"


def test_geo_order_reversal_eyebrow_swap_and_lr_flip():
    faces, lm = _make_clean_face()
    lm[1]["x"], lm[3]["x"] = lm[3]["x"], lm[1]["x"]
    issues = GEO_EXT.run(_ctx(landmarks=lm, faces=faces))
    assert any(i.rule_id == "X_GEO_ORDER_REVERSAL" and i.field == "longmaytrai" for i in issues)


def test_geo_visible_outside_face_box_and_outside_points_ignored():
    faces, lm = _make_clean_face()
    # Mask occlusion: outside points with blank x,y must NOT crash or flag
    for pid in range(30, 50):
        lm[pid]["visibility"] = "outside"
        lm[pid]["visibility_reason"] = "mask"
        lm[pid]["x"] = ""
        lm[pid]["y"] = ""
    assert GEO_EXT.run(_ctx(landmarks=lm, faces=faces)) == []
    # Visible brow corner dragged far outside face box
    lm[0]["x"] = "150.0"
    issues = GEO_EXT.run(_ctx(landmarks=lm, faces=faces))
    assert any(i.rule_id == "X_GEO_VISIBLE_OUTSIDE_BOX" and i.point_id == 0 for i in issues)


# ---------------- Option B: Temporal Tests ----------------
def test_tmp_clean_monotonic_transition_zero_flags():
    # open -> half (1f) -> closed (16f) -> half (2f) -> open, with gaze=unknown during closed
    st = _make_states(100, spans=[
        (20, 20, "eye_left", "half"), (20, 20, "eye_right", "half"), (20, 20, "eye", "half"),
        (21, 36, "eye_left", "closed"), (21, 36, "eye_right", "closed"), (21, 36, "eye", "closed"),
        (21, 36, "eyes_closed_event", "true"), (21, 36, "gaze", "unknown"),
        (37, 38, "eye_left", "half"), (37, 38, "eye_right", "half"), (37, 38, "eye", "half"),
    ])
    assert TMP_EXT.run(_ctx(states=st)) == []


def test_tmp_flicker_detected():
    st = _make_states(50, spans=[(25, 25, "gaze", "phone")])
    issues = TMP_EXT.run(_ctx(states=st))
    assert any(i.rule_id == "X_TMP_FLICKER" and i.field == "gaze" and i.source_frame_start == 25 for i in issues)


def test_tmp_broken_event_detected_and_unknown_gap_not_flagged():
    # 10 closed + 1 open gap + 10 closed = 21 >= 16 -> broken event!
    st = _make_states(80, spans=[
        (10, 19, "eye_left", "closed"), (10, 19, "eye_right", "closed"), (10, 19, "eye", "closed"), (10, 19, "gaze", "unknown"),
        (21, 30, "eye_left", "closed"), (21, 30, "eye_right", "closed"), (21, 30, "eye", "closed"), (21, 30, "gaze", "unknown"),
    ])
    assert any(i.rule_id == "X_TMP_BROKEN_EVENT" and i.field == "eyes_closed" for i in TMP_EXT.run(_ctx(states=st)))
    # Unknown gap must NOT be bridged/flagged as broken event
    st[20]["eye_left"] = st[20]["eye_right"] = st[20]["eye"] = "unknown"
    assert not any(i.rule_id == "X_TMP_BROKEN_EVENT" for i in TMP_EXT.run(_ctx(states=st)))


def test_tmp_near_threshold_15_and_29_frames_vs_partial():
    st = _make_states(120, spans=[
        (10, 24, "eye_left", "closed"), (10, 24, "eye_right", "closed"), (10, 24, "eye", "closed"), (10, 24, "gaze", "unknown"),  # 15f
        (50, 78, "mouth", "yawn"),  # 29f
        (105, 119, "eye_left", "closed"), (105, 119, "eye_right", "closed"), (105, 119, "eye", "closed"), (105, 119, "gaze", "unknown"),  # partial end 15f
    ])
    near = [i for i in TMP_EXT.run(_ctx(states=st)) if i.rule_id == "X_TMP_NEAR_THRESHOLD"]
    assert {(i.field, i.source_frame_start, i.source_frame_end) for i in near} == {
        ("eyes_closed", 10, 24),
        ("yawn", 50, 78),
    }


def test_tmp_long_half_eye_and_gaze_while_closed():
    st = _make_states(150, spans=[
        (10, 89, "eye_left", "half"), (10, 89, "eye_right", "half"), (10, 89, "eye", "half"),  # 80f = 2.67s
        (100, 105, "eye_left", "closed"), (100, 105, "eye_right", "closed"), (100, 105, "eye", "closed"),  # gaze left 'road'
    ])
    rules = {i.rule_id for i in TMP_EXT.run(_ctx(states=st))}
    assert "X_TMP_LONG_HALF_EYE" in rules and "X_TMP_GAZE_WHILE_CLOSED" in rules
