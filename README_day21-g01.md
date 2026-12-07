# Day 21 — group package day21-g01

Unzip at the root of your clone of the student repo (creates `data/manifests` and `data/prepared`).

* `data/prepared/*.mp4` — 3 synthetic cabin clips (cartoon driver, no real person), CFR 30 fps, 16 s.
* `data/prepared/anchors/*.png` — the synthetic landmark frames (3 per clip).
* `data/prepared/anchors/*r_lapa_*.jpg` — 1 real face(s) per clip from the LaPa dataset (see `data/ATTRIBUTION.md`;
  do not redistribute, do not commit to a public repo). Label the central face: `role=driver`, `face_uid=<clip_id>-drv`
  (clip id ends in `r`).
* `data/manifests/clips.csv, frame_map.csv` — the contract (frame mapping, permission refs).

Each member creates the tasks of their own clip on their own CVAT (dry-run first, then `--apply`):

    python -m dms_lab create-tasks --clips c1 --apply              # annotator A: state task c1 + landmark task (c1 images + real face c1r)
    python -m dms_lab create-tasks --clips c1 --replica 2 --apply  # independent annotator: overlap copy of c1 (3 synthetic images)

Track attribute `driver_id` for all three clips: `drv-g01`. Face box attribute `face_uid`: `<clip_id>-drv`.

Then run `python -m dms_lab preflight` and `python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21`.
There is no gold in this package.

## Real faces: which face to label

Some photos show more than one person. Label only the face whose centre is near the point below.

| image | landmark task | face centre (x, y) px | approx. face width px |
|---|---|---|---|
| `g01-c1r_lapa_3955689260_0.jpg` | `day21-g01-landmark-g01-c1` | (336, 348) | 189 |
| `g01-c2r_lapa_9241149237_0.jpg` | `day21-g01-landmark-g01-c2` | (262, 302) | 205 |
| `g01-c3r_lapa_3499930831_0.jpg` | `day21-g01-landmark-g01-c3` | (343, 394) | 302 |
