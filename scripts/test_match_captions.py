"""Run with python3 scripts/test_match_captions.py. Synthetic fixtures only."""
from contextlib import redirect_stdout, redirect_stderr
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

import match_captions as app


class TestSubtitles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def file(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8-sig")
        return path

    def test_rolling_vtt(self):
        track = app.Track(self.file("r.VTT", """WEBVTT

NOTE local example

alpha
00:01.050 --> 00:04.050 align:start
<c.red>Blue kite</c>
<00:02.500>over water

beta
00:03.000 --> 00:06.500
over water
at noon &amp; sunset
"""))
        self.assertEqual(app.context(track.cues, True), "Blue kite over water at noon & sunset")
        self.assertEqual(len(track.cues), 2)
        self.assertEqual(track.cues[1].text.splitlines()[0], "over water")
        self.assertEqual(track.select(0, 1050), [])
        self.assertEqual(track.select(4050, 6500), [track.cues[1]])

    def test_srt_and_nonoverlap(self):
        track = app.Track(self.file("clock.srt", """1
01:02:03,001 --> 01:02:10,010
Go home

2
01:02:04,000 --> 01:02:05,000
Wind!

3
01:02:12,000 --> 01:02:13,000
Wind!
"""))
        self.assertEqual(track.select(3729999, 3730000), [track.cues[0]])
        self.assertEqual(app.context(track.cues, True), "Go home Wind! Wind!")
        self.assertEqual(app.stamp(track.cues[0].start), "01:02:03.001")

    def test_json3(self):
        data = {"events": [{"tStartMs": 0}, {"tStartMs": 210, "segs": [{"utf8": "\n"}]},
                           {"tStartMs": 200, "dDurationMs": 800, "segs": [
                               {"utf8": "小舟"}, {"utf8": "来了", "tOffsetMs": 150}]},
                           {"tStartMs": 1200, "segs": [{"utf8": "小舟来了"}]}]}
        track = app.Track(self.file("boats.json3", json.dumps(data)))
        self.assertEqual([c.text for c in track.cues], ["小舟来了", "小舟来了"])
        self.assertEqual(app.context(track.cues, track.roll), "小舟来了 小舟来了")
        self.assertEqual(track.cues[1].end, 1201)

    def test_cli(self):
        index = self.file("data.csv", "来源,时间码,另一个时点,补充\nA,00:00:03,00:00:08,测试\nB,00:00:10,,甲\nC,00:00:03,,乙\n")
        a = self.file("a.srt","1\n00:00:02,500 --> 00:00:03,500\n=晴天\n")
        b = self.file("b.vtt","WEBVTT\n\n00:11.000 --> 00:12.000\n云\n")
        result = self.root / "private" / "test.csv"
        opts = ["--index", str(index), "--caption", f"A={a}", "--caption", f"B={b}",
                "--before", "0", "--after", "1", "--output", str(result)]
        with redirect_stdout(io.StringIO()):
            app.run(opts)
        with result.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["匹配状态"] for r in rows], ["窗口命中", "窗口无字幕"])
        self.assertEqual(rows[0]["补充"], "测试")
        self.assertEqual(rows[0][app.EXTRA[-2]], "'=晴天")
        self.assertIn("00:00:02.500", rows[0][app.EXTRA[-3]])
        self.assertEqual(rows[1][app.EXTRA[-1]], app.LIMIT)
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            app.run(opts)
        fields, data = app.join(index, {"B": app.Track(b)}, "另一个时点", 1, 2)
        self.assertEqual(data[0]["匹配状态"], "缺少时点")

    def test_corrupt_input(self):
        for bad in ["01:60:00", "1", "ABC", "00:00:01.1234"]:
            with self.assertRaises(ValueError):
                app.ms(bad)
        with self.assertRaises(ValueError):
            app.Track(self.file("zero.vtt", "WEBVTT\n\n00:10.000 --> 00:02.000\n舟\n"))
        with self.assertRaises(ValueError):
            app.Track(self.file("bad.json3", "{}"))


if __name__ == "__main__":
    unittest.main()
