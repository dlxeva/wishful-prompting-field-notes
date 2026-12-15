"""Run with a local folder containing <video-id>.en-orig.json3 for each source.
Include jNshDparTv8 (G4) for the Roblox comparison. Private TSVs stay local.
"""
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def cues(path):
    for event in json.loads(path.read_text(encoding="utf-8"))["events"]:
        text = "".join(s.get("utf8", "") for s in event.get("segs", [])).strip()
        if text:
            yield event["tStartMs"] // 1000, " ".join(text.split())

def grams(rows):
    words = re.findall("[a-z0-9]+", " ".join(s for _, s in rows).lower())
    return [tuple(words[i:i+8]) for i in range(len(words)-7)]

def main(folder):
    videos = json.loads((ROOT / "data/call.json").read_text())["videos"]
    out = ROOT / "private" / "call"
    out.mkdir(parents=True, exist_ok=True)
    refs = {}
    for v in [{"id":"jNshDparTv8","overlap":""}] + videos:
        key = v["id"]
        rows = list(cues(folder / (key + ".en-orig.json3")))
        chunks = grams(rows)
        if v["overlap"]:
            ref = refs[v["overlap"]]
            print(key, len(rows), v["overlap"], sum(g in ref for g in chunks), "/", len(chunks))
        else:
            refs["G4" if key=="jNshDparTv8" else "G5"] = set(chunks)
        with (out / (key + ".tsv")).open("w", encoding="utf-8") as f:
            for t,s in rows:
                print(t,datetime.timedelta(seconds=t),s,sep="\t",file=f)

if __name__ == "__main__":
    main(Path(sys.argv[1]))
