"""Check the pilot CSV offline. This checks its structure, not the footage."""
import csv
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "observations.csv"
FIELDS = (
    "observation_id source_index video_code spoken_at spoken_url review_at "
    "review_url evidence_type message_id summary_zh summary_en limitation_zh "
    "limitation_en"
).split()
# Channel upload IDs and durations in seconds. No requests are made to YouTube.
VIDEOS = {"G1": ("tYfRXRhD23I", 6836), "G3": ("8xag9P9CjBQ", 5622),
          "G4": ("jNshDparTv8", 21472)}
# Source indices identify rows in the original index. Keep the stable IDs with
# their source citations when reviewing, reordering or translating the rows.
SAMPLE = {
    "sent_message": {58, 59, 60, 62, 63, 64, 236, 237, 238, 239, 240, 297},
    "sent_with_reply": {252, 253, 288, 412},
    "omitted_from_message": {61},
    "speaker_withheld": {289},
    "queued": {290},
    "input_only": {330, 414},
    "captions_only": {282, 322},
}
GROUPS = {
    "G1-M004616": {58, 59, 60, 62, 63, 64},
    "G3-M003194": {236, 237, 238, 239, 240},
    "G3-M004018": {252, 253},
    "G4-M002023": {288},
    "G4-M003147": {297},
    "G4-M018969": {412},
}


def require(test, explanation):
    if not test:
        raise ValueError(explanation)


def check_link(row, prefix):
    code = row["video_code"]
    video_id, duration = VIDEOS[code]
    stamp = row[prefix + "_at"]
    require(re.fullmatch(r"[0-9]{2}:[0-5][0-9]:[0-5][0-9]", stamp),
            f"invalid {prefix} timestamp {stamp!r}")
    h, m, s = map(int, stamp.split(":"))
    seconds = h * 3600 + m * 60 + s
    require(seconds < duration, f"{prefix} timestamp outside {code}")
    url = f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"
    require(row[prefix + "_url"] == url, f"{prefix} link should be {url}")
    return seconds


def check_row(row):
    require(None not in row and None not in row.values(), "wrong field count")
    code = row["video_code"]
    require(code in VIDEOS, "unexpected video code")
    index = int(row["source_index"])
    kind = row["evidence_type"]
    require(index in SAMPLE.get(kind, set()), "source index or evidence type differs from pilot")
    start = check_link(row, "spoken")
    require(row["observation_id"] == f"{code}-{start:06d}", "observation ID mismatch")
    if kind == "captions_only":
        require(not row["review_at"] and not row["review_url"],
                "caption-only observations do not claim a screen check")
    else:
        review = check_link(row, "review")
        require(review >= start, "review precedes the observation")
    message = row["message_id"]
    if kind in ("sent_message", "sent_with_reply"):
        require(message == f"{code}-M{review:06d}", "message ID mismatch")
        require(index in GROUPS.get(message, set()), "unexpected message grouping")
    else:
        require(not message, "a message ID needs evidence of a sent message")
    for key in ("summary_zh", "summary_en", "limitation_zh", "limitation_en"):
        require(row[key].strip(), f"missing {key}")
    return index


def main():
    with DATA.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        require(reader.fieldnames == FIELDS, "unexpected CSV header")
        rows = list(reader)
    seen, ids, groups, types = set(), set(), Counter(), Counter()
    for line, row in enumerate(rows, 2):
        try:
            index = check_row(row)
            require(index not in seen, "duplicate source index")
            require(row["observation_id"] not in ids, "duplicate observation ID")
        except ValueError as error:
            raise ValueError(f"record {line}: {error}") from error
        seen.add(index)
        ids.add(row["observation_id"])
        types[row["evidence_type"]] += 1
        if row["message_id"]:
            groups[row["message_id"]] += 1
    require(seen == set().union(*SAMPLE.values()), "incomplete pilot sample")
    require(groups == Counter({k: len(v) for k, v in GROUPS.items()}),
            "unexpected message group sizes")
    require((len(rows), sum(groups.values()), len(groups)) == (23, 16, 6),
            "expected 23 observations, 16 linked rows and 6 sent messages")
    print(f"OK: {len(rows)} observations, {sum(groups.values())} linked rows, "
          f"{len(groups)} distinct sent messages.")
    for name in sorted(types):
        print(f"  {name}: {types[name]}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        raise SystemExit(f"Check failed: {exc}") from exc
