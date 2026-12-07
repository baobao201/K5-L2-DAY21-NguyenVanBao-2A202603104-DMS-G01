"""Check the Day21 G01 input package locally without creating CVAT tasks."""

import argparse
import csv
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_hash(path: Path, expected: str) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    require(digest.hexdigest() == expected.lower(), f"SHA-256 mismatch: {path}")


def check_video(path: Path, clip: dict[str, str], rows: list[dict[str, str]]) -> None:
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
            "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration",
            "-of", "json", str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    clip_id = clip["clip_id"]
    streams = json.loads(probe.stdout)["streams"]
    require(len(streams) == 1, f"{clip_id}: expected a video stream")
    actual = streams[0]
    fps = int(clip["fps_num"]) / int(clip["fps_den"])
    rate = f'{clip["fps_num"]}/{clip["fps_den"]}'
    count = int(clip["frame_count"])
    require(
        actual["width"] == int(clip["width"])
        and actual["height"] == int(clip["height"])
        and actual["r_frame_rate"] == actual["avg_frame_rate"] == rate
        and int(actual["nb_read_frames"]) == count
        and abs(float(actual["duration"]) - count / fps) <= 0.001,
        f"{clip_id}: video metadata differs from clips.csv",
    )
    require(len(rows) == count, f"{clip_id}: expected {count} video-frame rows")
    for index, row in enumerate(rows):
        require(
            row["source_frame"] == row["task_frame"] == str(index)
            and row["anchor"] == row["is_duplicate"] == "0"
            and abs(float(row["pts_ms"]) - index * 1000 / fps) <= 0.001
            and abs(float(row["end_pts_ms"]) - (index + 1) * 1000 / fps) <= 0.001,
            f"{clip_id}: invalid mapping at video frame {index}",
        )


def check_package(root: Path, require_private_images: bool) -> None:
    manifests = root / "manifests"
    anchor_dir = root / "prepared" / "anchors"
    clip_rows = read_csv(manifests / "clips.csv")
    clips = {row["clip_id"]: row for row in clip_rows}
    expected_ids = {f"g01-c{index}{suffix}" for index in (1, 2, 3) for suffix in ("", "r")}
    require(len(clip_rows) == len(expected_ids) and clips.keys() == expected_ids,
            "Expected exactly one row per clip ID g01-c1..c3 and g01-c1r..c3r")

    rows_by_clip: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in read_csv(manifests / "frame_map.csv"):
        require(row["clip_id"] in clips, f'Unknown clip ID in frame map: {row["clip_id"]}')
        rows_by_clip[row["clip_id"]].append(row)

    for clip_id, clip in sorted(clips.items()):
        rows = rows_by_clip[clip_id]
        if clip_id.endswith("r"):
            require(len(rows) == 1, f"{clip_id}: expected one LaPa row")
            still = rows[0]
            name = still["image_name"]
            require(
                Path(name).name == name and name.startswith(f"{clip_id}_lapa_") and name.endswith(".jpg")
                and still["anchor"] == "1" and still["source_frame"] == "0",
                f"{clip_id}: invalid LaPa mapping",
            )
            path = anchor_dir / name
            if require_private_images or path.is_file():
                check_hash(path, clip["sha256"].removeprefix("stills:"))
                print(f"{clip_id}: 1 LaPa image, SHA-256 OK")
            else:
                print(f"{clip_id}: LaPa image not present (obtain separately)")
            continue

        path = manifests / clip["source_uri"]
        check_hash(path, clip["sha256"])
        video_rows = sorted(
            (row for row in rows if not row["image_name"]),
            key=lambda row: int(row["source_frame"]),
        )
        check_video(path, clip, video_rows)

        anchors = [row for row in rows if row["image_name"]]
        require(len({row["image_name"] for row in anchors}) == len(anchors) == 3,
                f"{clip_id}: expected three distinct synthetic anchors")
        for anchor in anchors:
            frame = int(anchor["source_frame"])
            name = anchor["image_name"]
            require(0 <= frame < len(video_rows) and name == f"{clip_id}_f{frame:05d}.png",
                    f"{clip_id}: invalid anchor frame for {name}")
            require(anchor["anchor"] == "1" and anchor["pts_ms"] == video_rows[frame]["pts_ms"]
                    and anchor["end_pts_ms"] == video_rows[frame]["end_pts_ms"],
                    f"{clip_id}: invalid anchor timing for {name}")
            require((anchor_dir / name).is_file(), f"Missing synthetic anchor: {name}")
        print(f"{clip_id}: {len(video_rows)} video frames, SHA-256 OK, 3 synthetic anchors")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--require-private-images", action="store_true")
    args = parser.parse_args()
    try:
        check_package(args.package_root, args.require_private_images)
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Input check failed: {exc.stderr.strip() or exc}\n")
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Input check failed: {exc}\n")


if __name__ == "__main__":
    main()
