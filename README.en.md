# How does xQc change a prompt?

[Dec 15 follow-up](https://aizhiz.com/xqc-vibe-coding/#qcCall) · 7 caption tracks, 15 observations. [JSON](data/call.json)

[Open in English](https://aizhiz.com/xqc-vibe-coding/) · [Download the bilingual reader](https://github.com/dlxeva/wishful-prompting-field-notes/archive/refs/heads/main.zip) · [Read the essay in English](https://aizhiz.com/posts/xqc-vibe-coding-game-design/) · [Review 23 bilingual examples](data/observations.csv) · [中文](README.md)

xQc asks for vehicle blueprints, withdraws the request, then describes the view he wants from the driver's seat. Pause halfway through [00:53:14](https://www.youtube.com/watch?v=8xag9P9CjBQ&t=3194s). The proposal and its reversal are visible in the same message.

[GitHub Pages mirror](https://dlxeva.github.io/wishful-prompting-field-notes/#stories/unboxing?lang=en) · Open `docs/index.html` after unzipping. Switch between English and Chinese in the header or player. Search either language and export results in the current language. English descriptions are paraphrases.

The [English](data/index.en.csv) and [Chinese](data/index.csv) indexes cover 425 annotated segments from edited Roblox development videos. Four long cuts account for 419 segments. Two of eleven shorter edits contribute six additional segments. We used AI assistance to group automatic captions by intent and inspect selected frames. Sixteen segments can be linked to six distinct visible sent messages. The other records include commentary, spoken ideas and unconfirmed drafts. Eleven short excerpts distinguish on-screen text from caption text. Full transcripts and private chats are outside this release.

For a small reproducible check, read the [codebook](CODEBOOK.md), review the video links, then run `python3 scripts/check_pilot.py`. The script checks the 23-row manifest. It cannot verify the footage. Use [these earlier clues](EARLIER-EVIDENCE.md) to challenge the interpretation of the crate scene, or try [a paired exercise](docs/two-fridays.md) on an unrelated task. The source selection cannot establish skill gains or prompting success rates.

The self-contained reader in `docs/index.html` is built with `python3 scripts/build.py`. It includes a time-bucket word index and optional local subtitle matching. Captions you supply stay in your browser. Verify your own subtitle files against the corresponding edit before drawing conclusions. Please contribute timestamps and paraphrases through [the review template](.github/ISSUE_TEMPLATE/evidence.md).

Run `python3 scripts/call_captions.py DIRECTORY` with the seven tracks plus G4 named `VIDEO_ID.en-orig.json3`. Counts are matching eight-word windows over total windows, not duration. Local transcripts stay in `private/call/`.
