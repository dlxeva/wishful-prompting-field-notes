"""Reproduce the four-episode table. No network access or external packages."""
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODES = ("G1", "G2", "G3", "G4")
CATEGORIES = ("场内", "视听", "工具", "环境")


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def make_table(index, labels):
    main = [r for r in index if r["来源"] in EPISODES]
    checks = {r["片段ID"]: r for r in main if r["分类"] == "验收"}
    ids = [r["片段ID"] for r in labels]
    if len(set(ids)) != len(ids) or set(ids) != set(checks):
        raise ValueError("复核表与四期验收片段无法一一对应")
    groups = {k: Counter() for k in EPISODES}
    for r in main:
        counts = groups[r["来源"]]
        counts["全部"] += 1
        counts[r["分类"]] += 1
    for r in labels:
        original = checks[r["片段ID"]]
        if any(r[k] != original[k] for k in ("意图片段编号", "原声与画面")):
            raise ValueError("片段编号或链接不一致 " + r["片段ID"])
        if r["对象"] not in CATEGORIES or not r["判断理由"].strip():
            raise ValueError("请检查复核分类和理由 " + r["片段ID"])
        groups[original["来源"]][r["对象"]] += 1
    groups["合计"] = sum(groups.values(), Counter())
    fields = ("全部", "许愿", "验收", *CATEGORIES)
    lines = ["| " + " | ".join(("剪辑", *fields)) + " |",
             "|" + "---|" * (len(fields) + 1)]
    for key, c in groups.items():
        lines.append("| " + " | ".join([key] + [str(c[k]) for k in fields]) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    table = make_table(read("data/index.csv"), read("research/checks.csv"))
    print(table)
    if "--check" in sys.argv:
        if table not in (ROOT / "research/first-play.md").read_text(encoding="utf-8"):
            raise SystemExit("请同步研究笔记中的表格")
