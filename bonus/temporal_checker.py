"""Bonus Option B — Temporal Consistency & Drift Checker for DMS States/Events (read-only).

Implements `dms_lab.student_extensions.protocol.Extension` with `X_TMP_*` rule IDs.
Never modifies input CSV/XML files. All duration thresholds are derived from `cfg.fps_num / cfg.fps_den`.

Rules:
- X_TMP_FLICKER: isolated 1–2 frame A -> B -> A state spike on contiguous visible frames
  (does NOT flag monotonic transitions such as open -> half -> closed).
- X_TMP_BROKEN_EVENT: two same-type qualifying evidence runs separated by a 1–2 frame definite gap
  whose merged span meets the event threshold (catches accidental keyframe drop/split).
- X_TMP_NEAR_THRESHOLD: non-partial evidence run falling 1–2 frames (eyes_closed) or 1–3 frames
  (yawn/phone) below the event threshold (priority review queue for boundary accuracy).
- X_TMP_LONG_HALF_EYE: continuous eye=half plateau >= 2.0 s (catches forgotten CVAT keyframe drift,
  such as the real 171-frame bug g01-c1 f297..467 in Round 1 missed by baseline checks).
- X_TMP_GAZE_WHILE_CLOSED: policy review flag when both eye_left and eye_right are closed yet gaze
  is given a definite target (!= unknown).

Author: Nguyen Tuan Diep (2A202603057) — Group G01, Day 21 DMS Lab.
"""
from __future__ import annotations

import math
from collections import defaultdict

from dms_lab.events import UNOBSERVABLE
from dms_lab.report import Issue
from dms_lab.schema import event_defs
from dms_lab.student_extensions.protocol import ExtensionContext
from dms_lab.timeutil import meets_threshold

FLICKER_FIELDS = ("eye_left", "eye_right", "eye", "mouth", "head", "gaze")


def _value_runs(rows: list[dict], field: str) -> list[tuple[int, int, str]]:
    """Split contiguous visible rows into maximal constant-value runs (idx_start, idx_end, val)."""
    out: list[tuple[int, int, str]] = []
    for i, r in enumerate(rows):
        if r.get("visible_track") != "1":
            continue
        val = r.get(field, "")
        sf = int(r["source_frame"])
        if out and out[-1][2] == val and int(rows[out[-1][1]]["source_frame"]) == sf - 1 and out[-1][1] == i - 1:
            out[-1] = (out[-1][0], i, val)
        else:
            out.append((i, i, val))
    return out


def _threshold_frames(rule: str, fps: float) -> int:
    """Minimum inclusive integer frame count meeting `rule` at given CFR fps."""
    if rule == "gt_half_s":
        return math.floor(0.5 * fps) + 1
    if rule == "ge_1s":
        return math.ceil(1.0 * fps)
    return math.ceil(1.0 * fps)


class TemporalChecker:
    """Read-only temporal QC checker for DMS video state tracks."""

    name = "g01-temporal-checker"
    rule_ids = (
        "X_TMP_FLICKER",
        "X_TMP_BROKEN_EVENT",
        "X_TMP_NEAR_THRESHOLD",
        "X_TMP_LONG_HALF_EYE",
        "X_TMP_GAZE_WHILE_CLOSED",
    )

    def __init__(
        self,
        max_flicker_frames: int = 2,
        max_gap_frames: int = 2,
        near_ratio: float = 0.125,
        long_half_seconds: float = 2.0,
    ) -> None:
        self.max_flicker_frames = max_flicker_frames
        self.max_gap_frames = max_gap_frames
        self.near_ratio = near_ratio
        self.long_half_seconds = long_half_seconds

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        issues: list[Issue] = []
        fps = ctx.cfg.fps_num / ctx.cfg.fps_den
        evd = event_defs(ctx.cfg)
        long_half_min = math.ceil(self.long_half_seconds * fps)

        by_clip: dict[str, list[dict]] = defaultdict(list)
        for r in ctx.states:
            by_clip[r["clip_id"]].append(r)

        for clip in sorted(by_clip):
            rows = sorted(by_clip[clip], key=lambda r: int(r["source_frame"]))
            n = len(rows)
            if n == 0:
                continue

            # 1. X_TMP_FLICKER: isolated A -> B (len <= max_flicker_frames) -> A on contiguous frames
            for field in FLICKER_FIELDS:
                vruns = _value_runs(rows, field)
                for k in range(1, len(vruns) - 1):
                    ps, pe, pval = vruns[k - 1]
                    ms, me, mval = vruns[k]
                    ns, ne, nval = vruns[k + 1]
                    # Must be strictly contiguous visible frames (no outside gap)
                    if pe + 1 != ms or me + 1 != ns:
                        continue
                    if int(rows[ms]["source_frame"]) != int(rows[pe]["source_frame"]) + 1:
                        continue
                    if int(rows[ns]["source_frame"]) != int(rows[me]["source_frame"]) + 1:
                        continue
                    mlen = me - ms + 1
                    if mlen <= self.max_flicker_frames and pval == nval and mval != pval:
                        s_f, e_f = int(rows[ms]["source_frame"]), int(rows[me]["source_frame"])
                        issues.append(Issue(
                            rule_id="X_TMP_FLICKER",
                            severity="review",
                            clip_id=clip,
                            source_frame_start=s_f,
                            source_frame_end=e_f,
                            field=field,
                            observed=f"isolated {mlen}-frame spike '{mval}' inside '{pval}' ({s_f}..{e_f})",
                            expected=f"verify whether real micro-change or accidental {mlen}-frame keyframe jump",
                            evidence_ref=f"states.csv source_frame {s_f}..{e_f}",
                        ))

            # 2 & 3. Event evidence runs: X_TMP_BROKEN_EVENT and X_TMP_NEAR_THRESHOLD
            for ev_name, d in evd.items():
                ef = d["evidence"]["field"]
                ev_val = d["evidence"]["value"]
                rule = d["rule"]
                thr = _threshold_frames(rule, fps)
                near_band = max(2, math.floor(thr * self.near_ratio))

                ev_runs = [(s, e) for s, e, v in _value_runs(rows, ef) if v == ev_val]

                # 2. X_TMP_BROKEN_EVENT
                for k in range(len(ev_runs) - 1):
                    s1, e1 = ev_runs[k]
                    s2, e2 = ev_runs[k + 1]
                    gap_start, gap_end = e1 + 1, s2 - 1
                    gap_len = gap_end - gap_start + 1
                    if 1 <= gap_len <= self.max_gap_frames:
                        gap_rows = rows[gap_start : gap_end + 1]
                        # Only flag if gap frames are visible and NOT unobservable (guideline forbids bridging over unknown/outside)
                        if all(r.get("visible_track") == "1" and r.get(ef) not in UNOBSERVABLE for r in gap_rows):
                            merged_len = e2 - s1 + 1
                            if meets_threshold(rule, merged_len, ctx.cfg.fps_num, ctx.cfg.fps_den):
                                gs_f = int(rows[gap_start]["source_frame"])
                                ge_f = int(rows[gap_end]["source_frame"])
                                r1_s, r1_e = int(rows[s1]["source_frame"]), int(rows[e1]["source_frame"])
                                r2_s, r2_e = int(rows[s2]["source_frame"]), int(rows[e2]["source_frame"])
                                issues.append(Issue(
                                    rule_id="X_TMP_BROKEN_EVENT",
                                    severity="review",
                                    clip_id=clip,
                                    source_frame_start=gs_f,
                                    source_frame_end=ge_f,
                                    field=ev_name,
                                    observed=f"{gap_len}-frame gap between {ef}={ev_val} runs ({r1_s}..{r1_e}) and ({r2_s}..{r2_e}); merged={merged_len}f >= {thr}f",
                                    expected="check whether event was accidentally split by a stray keyframe",
                                    evidence_ref=f"states.csv source_frame {r1_s}..{r2_e}",
                                ))

                # 3. X_TMP_NEAR_THRESHOLD (strictly below thr, within near_band, non-partial)
                for s, e in ev_runs:
                    partial = (s == 0) or (e == n - 1)
                    if partial:
                        continue
                    rlen = e - s + 1
                    if thr - near_band <= rlen < thr:
                        s_f, e_f = int(rows[s]["source_frame"]), int(rows[e]["source_frame"])
                        issues.append(Issue(
                            rule_id="X_TMP_NEAR_THRESHOLD",
                            severity="review",
                            clip_id=clip,
                            source_frame_start=s_f,
                            source_frame_end=e_f,
                            field=ev_name,
                            observed=f"{ef}={ev_val} for {rlen} frames ({rlen}/{thr} threshold; {thr - rlen}f short)",
                            expected=f"double-check start/end boundaries ({s_f - 1}, {s_f}, {e_f}, {e_f + 1}); threshold={thr}f @ {fps:g}fps",
                            evidence_ref=f"states.csv source_frame {s_f}..{e_f}",
                        ))

            # 4. X_TMP_LONG_HALF_EYE (keyframe drift detector)
            for s, e, val in _value_runs(rows, "eye"):
                if val == "half":
                    rlen = e - s + 1
                    if rlen >= long_half_min:
                        s_f, e_f = int(rows[s]["source_frame"]), int(rows[e]["source_frame"])
                        issues.append(Issue(
                            rule_id="X_TMP_LONG_HALF_EYE",
                            severity="review",
                            clip_id=clip,
                            source_frame_start=s_f,
                            source_frame_end=e_f,
                            field="eye",
                            observed=f"continuous eye=half for {rlen} frames ({rlen / fps:.2f}s >= {self.long_half_seconds:g}s)",
                            expected="verify against video whether sustained droop or forgotten CVAT open keyframe",
                            evidence_ref=f"states.csv source_frame {s_f}..{e_f}",
                        ))

            # 5. X_TMP_GAZE_WHILE_CLOSED (both eyes closed + definite gaze)
            bad_gaze_runs: list[tuple[int, int]] = []
            for i, r in enumerate(rows):
                if (
                    r.get("visible_track") == "1"
                    and r.get("eye_left") == "closed"
                    and r.get("eye_right") == "closed"
                    and r.get("gaze") not in ("unknown", "", None)
                ):
                    if bad_gaze_runs and bad_gaze_runs[-1][1] == i - 1:
                        bad_gaze_runs[-1] = (bad_gaze_runs[-1][0], i)
                    else:
                        bad_gaze_runs.append((i, i))
            for s, e in bad_gaze_runs:
                s_f, e_f = int(rows[s]["source_frame"]), int(rows[e]["source_frame"])
                gvals = sorted({rows[j]["gaze"] for j in range(s, e + 1)})
                issues.append(Issue(
                    rule_id="X_TMP_GAZE_WHILE_CLOSED",
                    severity="review",
                    clip_id=clip,
                    source_frame_start=s_f,
                    source_frame_end=e_f,
                    field="gaze",
                    observed=f"definite gaze={','.join(gvals)} while both eyes closed ({e - s + 1}f)",
                    expected="policy check: set gaze=unknown when eyelids hide pupils (or document fixture convention)",
                    evidence_ref=f"states.csv source_frame {s_f}..{e_f}",
                ))

        return issues


EXTENSION = TemporalChecker()
