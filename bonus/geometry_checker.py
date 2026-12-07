"""Bonus Option A — Scale-Invariant Landmark Geometry Checker (read-only).

Implements `dms_lab.student_extensions.protocol.Extension` with `X_GEO_*` rule IDs.
Never modifies input CSV/XML files. All geometric tolerances are normalized to
cluster span or face bounding-box diagonal (no fixed pixel thresholds).

Rules:
- X_GEO_SELF_INTERSECT: proper crossing of non-adjacent edges in closed clusters
  (ignores collinear/touching closed eyelids and closed lips — passes T06, catches T07).
- X_GEO_INNER_OUTSIDE_OUTER: inner lip (moitrong p42..p49) point outside outer lip
  (moingoai p30..p41) polygon beyond relative tolerance (2% of outer-lip span — catches T08).
- X_GEO_ORDER_REVERSAL: image-space left->right / top->bottom ordering violation or
  left/right eye/brow side swap (guards against collinear ID swaps on open polylines).
- X_GEO_VISIBLE_OUTSIDE_BOX: visible landmark outside its grouped face box beyond
  a relative margin (5% of face box diagonal).

Author: Nguyen Tuan Diep (2A202603057) — Group G01, Day 21 DMS Lab.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Iterable

from dms_lab.report import Issue
from dms_lab.student_extensions.protocol import ExtensionContext

Point = tuple[float, float]


def _parse_xy(row: dict) -> Point | None:
    if row.get("visibility") == "outside":
        return None
    xs, ys = row.get("x", ""), row.get("y", "")
    if xs == "" or ys == "":
        return None
    try:
        x, y = float(xs), float(ys)
    except ValueError:
        return None
    if not (math.isfinite(x) and math.isfinite(y)):
        return None
    return (x, y)


def _orient(a: Point, b: Point, c: Point) -> float:
    """Signed twice-area of triangle (a, b, c)."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def proper_segment_intersect(a: Point, b: Point, c: Point, d: Point, scale: float) -> bool:
    """Return True iff closed segments ab and cd cross STRICTLY in their interiors.

    Collinear overlaps, T-junctions, and shared/touching endpoints return False so that
    valid closed eyelids and tightly closed lips are NOT flagged as self-intersections.
    Tolerance scales with `scale**2` for complete resolution/face-size invariance.
    """
    if scale <= 0.0:
        return False
    # Quick bounding-box rejection
    if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]):
        return False
    if max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1]):
        return False
    eps = 1e-6 * (scale * scale)
    o1 = _orient(a, b, c)
    o2 = _orient(a, b, d)
    o3 = _orient(c, d, a)
    o4 = _orient(c, d, b)
    ab_straddles = (o1 > eps and o2 < -eps) or (o1 < -eps and o2 > eps)
    cd_straddles = (o3 > eps and o4 < -eps) or (o3 < -eps and o4 > eps)
    return ab_straddles and cd_straddles


def point_to_segment_distance(p: Point, a: Point, b: Point) -> float:
    """Euclidean distance from point p to finite segment ab."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = p[0] - a[0], p[1] - a[1]
    seg_len2 = vx * vx + vy * vy
    if seg_len2 <= 1e-18:
        return math.hypot(wx, wy)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x, proj_y = a[0] + t * vx, a[1] + t * vy
    return math.hypot(p[0] - proj_x, p[1] - proj_y)


def polygon_area(poly: list[Point]) -> float:
    """Unsigned area via shoelace formula."""
    n = len(poly)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * abs(s)


def point_in_polygon(p: Point, poly: list[Point]) -> bool:
    """Even-odd ray-casting test for point p strictly inside simple polygon poly."""
    px, py = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            x_hit = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < x_hit:
                inside = not inside
    return inside


def _bbox_span(pts: Iterable[Point]) -> float:
    pts_list = list(pts)
    if not pts_list:
        return 0.0
    xs = [p[0] for p in pts_list]
    ys = [p[1] for p in pts_list]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def _eye_roll_degrees(pts: dict[int, Point]) -> float | None:
    """Estimate head roll angle from outer eye corners p14 and p26."""
    if 14 not in pts or 26 not in pts:
        return None
    dx = pts[26][0] - pts[14][0]
    dy = pts[26][1] - pts[14][1]
    if math.hypot(dx, dy) <= 1e-9:
        return None
    return math.degrees(math.atan2(dy, dx))


class GeometryChecker:
    """Read-only scale-invariant landmark topology & geometry extension."""

    name = "g01-geometry-checker"
    rule_ids = (
        "X_GEO_SELF_INTERSECT",
        "X_GEO_INNER_OUTSIDE_OUTER",
        "X_GEO_ORDER_REVERSAL",
        "X_GEO_VISIBLE_OUTSIDE_BOX",
    )

    def __init__(
        self,
        lip_tol_ratio: float = 0.02,
        box_margin_ratio: float = 0.05,
        order_tol_ratio: float = 0.03,
        max_roll_deg: float = 35.0,
    ) -> None:
        self.lip_tol_ratio = lip_tol_ratio
        self.box_margin_ratio = box_margin_ratio
        self.order_tol_ratio = order_tol_ratio
        self.max_roll_deg = max_roll_deg

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        issues: list[Issue] = []

        faces_by_key: dict[tuple, dict] = {}
        for f in ctx.faces:
            key = (f["clip_id"], f["source_frame"], f["image_name"], f["group_id"])
            faces_by_key[key] = f

        lm_by_key: dict[tuple, list[dict]] = defaultdict(list)
        for r in ctx.landmarks:
            key = (r["clip_id"], r["source_frame"], r["image_name"], r["group_id"])
            lm_by_key[key].append(r)

        for key in sorted(lm_by_key):
            clip, sf, img, gid = key
            rows = lm_by_key[key]
            face = faces_by_key.get(key)
            face_uid = rows[0].get("face_uid", "") or (face.get("face_uid", "") if face else "")
            pts: dict[int, Point] = {}
            vis_map: dict[int, str] = {}
            for r in rows:
                pid_s = str(r.get("point_id", ""))
                if not pid_s.isdigit():
                    continue
                pid = int(pid_s)
                vis_map[pid] = r.get("visibility", "")
                xy = _parse_xy(r)
                if xy is not None:
                    pts[pid] = xy

            face_diag = 0.0
            box = None
            if face is not None:
                try:
                    x1, y1, x2, y2 = float(face["x1"]), float(face["y1"]), float(face["x2"]), float(face["y2"])
                    if all(math.isfinite(v) for v in (x1, y1, x2, y2)) and x2 > x1 and y2 > y1:
                        box = (x1, y1, x2, y2)
                        face_diag = math.hypot(x2 - x1, y2 - y1)
                except (KeyError, ValueError):
                    pass

            ev_ref = f"{img} group {gid}"
            sf_int = int(sf) if str(sf).isdigit() else sf

            # 1. X_GEO_SELF_INTERSECT on closed clusters
            for sk_name, sk in ctx.cfg.skeletons.items():
                if not sk.closed:
                    continue
                ids = list(sk.ids)
                n = len(ids)
                edges: list[tuple[int, int, Point, Point]] = []
                for i in range(n):
                    u, v = ids[i], ids[(i + 1) % n]
                    if u in pts and v in pts:
                        edges.append((u, v, pts[u], pts[v]))
                if len(edges) < 4:
                    continue
                cluster_scale = _bbox_span(pts[i] for i in ids if i in pts) or face_diag
                crossings: list[str] = []
                for i in range(len(edges)):
                    u1, v1, a, b = edges[i]
                    for j in range(i + 1, len(edges)):
                        u2, v2, c, d = edges[j]
                        if len({u1, v1, u2, v2}) < 4:
                            continue  # adjacent edges share a vertex
                        if proper_segment_intersect(a, b, c, d, cluster_scale):
                            crossings.append(f"({u1}-{v1})x({u2}-{v2})")
                if crossings:
                    issues.append(Issue(
                        rule_id="X_GEO_SELF_INTERSECT",
                        severity="error",
                        clip_id=clip,
                        source_frame_start=sf_int,
                        source_frame_end=sf_int,
                        face_uid=face_uid,
                        field=sk_name,
                        observed=f"{len(crossings)} proper crossing(s): {', '.join(crossings[:4])}",
                        expected="simple closed contour with no crossing non-adjacent edges (touching/collinear allowed)",
                        evidence_ref=ev_ref,
                    ))

            # 2. X_GEO_INNER_OUTSIDE_OUTER (moitrong inside moingoai)
            outer_ids = list(ctx.cfg.skeletons["moingoai"].ids)
            inner_ids = list(ctx.cfg.skeletons["moitrong"].ids)
            if all(pid in pts for pid in outer_ids):
                outer_poly = [pts[pid] for pid in outer_ids]
                outer_span = _bbox_span(outer_poly) or face_diag
                tol = self.lip_tol_ratio * outer_span
                is_flat = polygon_area(outer_poly) <= 1e-4 * (outer_span * outer_span)
                for pid in inner_ids:
                    if pid not in pts:
                        continue
                    q = pts[pid]
                    min_d = min(
                        point_to_segment_distance(q, outer_poly[i], outer_poly[(i + 1) % len(outer_poly)])
                        for i in range(len(outer_poly))
                    )
                    inside = (not is_flat) and point_in_polygon(q, outer_poly)
                    if not inside and min_d > tol:
                        issues.append(Issue(
                            rule_id="X_GEO_INNER_OUTSIDE_OUTER",
                            severity="error",
                            clip_id=clip,
                            source_frame_start=sf_int,
                            source_frame_end=sf_int,
                            face_uid=face_uid,
                            point_id=pid,
                            field="moitrong",
                            observed=f"p{pid} outside moingoai by {min_d:.2f} px ({min_d / outer_span:.3f}x lip span > {self.lip_tol_ratio:.3f})",
                            expected="inner lip points lie inside or on outer lip contour",
                            evidence_ref=ev_ref,
                        ))

            # 3. X_GEO_ORDER_REVERSAL (scale-invariant image-space order, gated on moderate head roll)
            roll = _eye_roll_degrees(pts)
            upright = roll is None or abs(roll) <= self.max_roll_deg
            # Always check left/right swap even if roll looks ~180 deg!
            if 14 in pts and 26 in pts and pts[14][0] > pts[26][0]:
                # Only if not a genuine inverted upside-down image (|dy| small)
                if abs(pts[26][1] - pts[14][1]) < abs(pts[14][0] - pts[26][0]):
                    issues.append(Issue(
                        rule_id="X_GEO_ORDER_REVERSAL",
                        severity="review",
                        clip_id=clip,
                        source_frame_start=sf_int,
                        source_frame_end=sf_int,
                        face_uid=face_uid,
                        field="mattrai/matphai",
                        observed=f"p14.x={pts[14][0]:.1f} > p26.x={pts[26][0]:.1f} (image left/right swapped?)",
                        expected="image-left outer eye corner p14 left of image-right outer eye corner p26",
                        evidence_ref=ev_ref,
                    ))
            if upright:
                for sk_name, axis in (("longmaytrai", 0), ("longmayphai", 0), ("songmui", 1)):
                    ids = [i for i in ctx.cfg.skeletons[sk_name].ids if i in pts]
                    if len(ids) < 2:
                        continue
                    coords = [pts[i][axis] for i in ids]
                    span = max(coords) - min(coords)
                    if span <= 1e-6:
                        continue
                    tol = self.order_tol_ratio * span
                    bad_pairs = [
                        f"p{ids[k]}->p{ids[k+1]}"
                        for k in range(len(ids) - 1)
                        if pts[ids[k + 1]][axis] < pts[ids[k]][axis] - tol
                    ]
                    if bad_pairs:
                        axis_lbl = "x (left->right)" if axis == 0 else "y (top->bottom)"
                        issues.append(Issue(
                            rule_id="X_GEO_ORDER_REVERSAL",
                            severity="review",
                            clip_id=clip,
                            source_frame_start=sf_int,
                            source_frame_end=sf_int,
                            face_uid=face_uid,
                            field=sk_name,
                            observed=f"non-monotonic {axis_lbl} at {', '.join(bad_pairs)}",
                            expected=f"monotonic increasing {axis_lbl} along {sk_name}",
                            evidence_ref=ev_ref,
                        ))
                for sk_name, left_id, right_id in (
                    ("mattrai", 14, 18),
                    ("matphai", 22, 26),
                    ("moingoai", 30, 36),
                    ("moitrong", 42, 46),
                ):
                    if left_id in pts and right_id in pts:
                        span = _bbox_span(pts[i] for i in ctx.cfg.skeletons[sk_name].ids if i in pts)
                        if span > 1e-6 and pts[left_id][0] > pts[right_id][0] + self.order_tol_ratio * span:
                            issues.append(Issue(
                                rule_id="X_GEO_ORDER_REVERSAL",
                                severity="review",
                                clip_id=clip,
                                source_frame_start=sf_int,
                                source_frame_end=sf_int,
                                face_uid=face_uid,
                                field=sk_name,
                                observed=f"corner p{left_id}.x={pts[left_id][0]:.1f} > p{right_id}.x={pts[right_id][0]:.1f}",
                                expected=f"p{left_id} (image-left corner) left of p{right_id} (image-right corner)",
                                evidence_ref=ev_ref,
                            ))

            # 4. X_GEO_VISIBLE_OUTSIDE_BOX (relative margin = 5% of face box diagonal)
            if box is not None and face_diag > 0.0:
                x1, y1, x2, y2 = box
                margin = self.box_margin_ratio * face_diag
                for pid, (px, py) in sorted(pts.items()):
                    if vis_map.get(pid) != "visible":
                        continue
                    dx = max(x1 - px, px - x2, 0.0)
                    dy = max(y1 - py, py - y2, 0.0)
                    dist = math.hypot(dx, dy)
                    if dist > margin:
                        issues.append(Issue(
                            rule_id="X_GEO_VISIBLE_OUTSIDE_BOX",
                            severity="review",
                            clip_id=clip,
                            source_frame_start=sf_int,
                            source_frame_end=sf_int,
                            face_uid=face_uid,
                            point_id=pid,
                            field=ctx.cfg.point_to_skeleton.get(pid, "landmark"),
                            observed=f"visible p{pid}=({px:.1f},{py:.1f}) outside face box by {dist:.1f} px ({dist / face_diag:.3f}x diag > {self.box_margin_ratio:.3f})",
                            expected="visible points inside grouped face box (within 5% diagonal margin)",
                            evidence_ref=ev_ref,
                        ))

        return issues


EXTENSION = GeometryChecker()
