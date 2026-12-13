#!/usr/bin/env python3
"""Join a local research index to local captions. Never retrieves media or sends data."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from dataclasses import dataclass
import html
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXTRA = ("回查时点列", "字幕文件名", "窗口起点", "窗口终点", "匹配状态", "命中条数",
         "字幕逐条（含起止）", "字幕上下文（折叠滚动重复）", "字幕证据边界")
LIMIT = "字幕窗口只用于定位口述，可能含他人、转写错误或剪辑。不能证明逐字提交、助手执行或修改生效。"
STAMP = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?")
TIMING = re.compile(r"^\s*(\S+)\s*-->\s*(\S+)(?:\s+.*)?$")
TAGS = re.compile(r"</?(?:c|v|i|b|u|ruby|rt|lang)(?=[.\s>])[^>]*>|<[\d:.,]+>", re.I)


def ms(s):
    m = STAMP.fullmatch(s.strip())
    if not m or int(m[2]) > 59 or int(m[3]) > 59:
        raise ValueError("时间码应为 HH:MM:SS 或 MM:SS，可含毫秒")
    return ((int(m[1] or 0) * 60 + int(m[2])) * 60 + int(m[3])) * 1000 + int((m[4] or "0").ljust(3, "0"))


def stamp(t):
    secs, frac = divmod(t, 1000)
    mins, sec = divmod(secs, 60)
    hour, minute = divmod(mins, 60)
    return f"{hour:02d}:{minute:02d}:{sec:02d}.{frac:03d}"


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    text: str


def timed_cues(raw):
    for number, block in enumerate(re.split(r"\n[ \t]*\n+", raw.strip()), 1):
        lines = block.splitlines()
        if not lines or re.match(r"^(NOTE|STYLE|REGION)(?:\s|$)", lines[0].strip()):
            continue
        for i, line in enumerate(lines[:2]):  # optional cue ID or sequence number
            found = TIMING.match(line)
            if found:
                start, end = map(ms, found.groups())
                text = html.unescape(TAGS.sub("", "\n".join(lines[i+1:]))).strip()
                if end <= start:
                    raise ValueError(f"字幕块 {number} 的结束时间不晚于起点")
                if text:
                    yield Cue(start, end, text)
                break
        else:
            if "-->" in block:
                raise ValueError(f"字幕块 {number} 的时间行无法解析")


def youtube_cues(raw):
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("events"), list):
        raise ValueError("JSON3 缺少 events 列表")
    for n, ev in enumerate(data["events"], 1):
        try:
            text = "".join(seg.get("utf8", "") for seg in ev.get("segs", [])).strip()
            if not text:  # positioning or newline-only event
                continue
            start = int(ev["tStartMs"])
            length = int(ev.get("dDurationMs", 0))
            if start < 0 or length < 0:
                raise ValueError
            yield Cue(start, start + max(length, 1), text)
        except (AttributeError, TypeError, KeyError, ValueError) as err:
            raise ValueError(f"无法解析 JSON3 第 {n} 个事件") from err


class Track:
    def __init__(self, path):
        suffix = path.suffix.lower()
        if suffix not in {".srt", ".vtt", ".json3"}:
            raise ValueError("字幕格式须为 .vtt、.srt 或 .json3")
        self.name = path.name
        self.roll = suffix != ".json3"
        reader = timed_cues if self.roll else youtube_cues
        self.cues = sorted(reader(path.read_text(encoding="utf-8-sig")), key=lambda c: c.start)
        if not self.cues:
            raise ValueError(f"{self.name} 中没有可用字幕")
        self.starts, self.ends = [], []
        furthest = 0
        for c in self.cues:
            self.starts.append(c.start)
            furthest = max(furthest, c.end)
            self.ends.append(furthest)

    def select(self, start, end):
        # Prefix maxima handle long cues whose end comes after a later cue's end.
        i, j = bisect_right(self.ends, start), bisect_left(self.starts, end)
        return [c for c in self.cues[i:j] if c.end > start]


def context(cues, roll):
    """Heuristic display only. The separate timestamped field preserves repeats."""
    words, prev = [], None
    for cue in cues:
        tokens, skip = cue.text.split(), 0
        if prev and cue == prev:
            continue
        if roll and prev and cue.start <= prev.end:
            old = prev.text.split()
            for n in range(min(len(old), len(tokens)), 0, -1):
                if old[-n:] == tokens[:n] and (n >= 2 or cue.start < prev.end and
                        (len(old) == 1 or prev.text.splitlines()[-1].strip() == tokens[0])):
                    skip = n
                    break
        words.extend(tokens[skip:])
        prev = cue
    return " ".join(words)


def field(value):
    # Avoid executing caption text as a formula in common spreadsheet programs.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def join(index, tracks, column, before, after):
    with index.open(encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f)
        columns = table.fieldnames or []
        if not {"来源", column}.issubset(columns):
            raise ValueError(f"索引须包含 来源 和 {column} 两列")
        if set(columns).intersection(EXTRA) or len(set(columns)) != len(columns):
            raise ValueError("请使用未合并、列名唯一的索引 CSV")
        output, seen = [], set()
        for n, row in enumerate(table, 2):
            if None in row or None in row.values():
                raise ValueError(f"索引第 {n} 行的列数不一致")
            key = row["来源"].strip()
            if key not in tracks:
                continue
            seen.add(key)
            track = tracks[key]
            left = right = ""
            matches = []
            status = "缺少时点"
            if row[column].strip():
                try:
                    t = ms(row[column])
                except ValueError as err:
                    raise ValueError(f"索引第 {n} 行的{column}无效") from err
                lo, hi = max(0, t - before * 1000), t + after * 1000
                left, right = stamp(lo), stamp(hi)
                matches = track.select(lo, hi)
                status = "窗口命中" if matches else "窗口无字幕"
            timed = "\n".join(f"[{stamp(c.start)} → {stamp(c.end)}] {c.text}" for c in matches)
            row.update(zip(EXTRA, (column, track.name, left, right, status, str(len(matches)),
                                   timed, context(matches, track.roll), LIMIT)))
            output.append(row)
    missing = set(tracks) - seen
    if missing:
        raise ValueError("索引没有这些来源：" + ", ".join(sorted(missing)))
    return columns + list(EXTRA), output


def run(argv=None):
    parser = argparse.ArgumentParser(description="用本地字幕回查索引。命中只代表时段重叠，不能证明逐字提交。")
    parser.add_argument("--caption", action="append", required=True, metavar="来源=文件",
                        help="每个来源一份本地字幕，可多次指定")
    parser.add_argument("--index", type=Path, default=ROOT / "data" / "index.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "private" / "caption_review.csv")
    parser.add_argument("--time-column", default="时间码", help="也可选 屏幕复核时间")
    parser.add_argument("--before", type=int, default=5, help="向前秒数，默认 5")
    parser.add_argument("--after", type=int, default=20, help="向后秒数，默认 20")
    args = parser.parse_args(argv)
    if args.before < 0 or args.after < 1:
        parser.error("--before 至少为 0，--after 至少为 1")
    if args.output.suffix.lower() != ".csv":
        parser.error("请指定新的 .csv 输出文件")
    try:
        tracks = {}
        for pair in args.caption:
            key, sep, name = pair.partition("=")
            key = key.strip()
            if not (key and sep and name) or key in tracks:
                raise ValueError("参数须为 来源=文件，每个来源只能指定一次")
            tracks[key] = Track(Path(name).expanduser())
        names, records = join(args.index.expanduser(), tracks, args.time_column, args.before, args.after)
        dest = args.output.expanduser()
        dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with open(dest, "x", encoding="utf-8-sig", newline="",
                       opener=lambda path, flags: os.open(path, flags, 0o600)) as f:
            writer = csv.DictWriter(f, fieldnames=names)
            writer.writeheader()
            writer.writerows({k: field(v) for k, v in r.items()} for r in records)
    except FileExistsError:
        parser.error("目标已存在，不覆盖。请用 --output 指定新文件")
    except (ValueError, OSError, csv.Error) as err:
        parser.error(str(err))
    summary = Counter(row["匹配状态"] for row in records)
    print(f"已写入 {dest}，共 {len(records)} 行。" + " ".join(f"{k} {v}" for k, v in summary.items()))
    print(LIMIT)


if __name__ == "__main__":
    run()
