---
name: bindeck-release
description: Validate, document and package an English BinDeck launcher release or a Cardputer ADV RAM port with reproducible screenshots.
---

1. From the repository root check `git status --short`. Isolate the target and preserve unrelated files.
2. For the launcher run `python build.py --preview`, `python build.py --hello`, `python build.py` and `python check.py Firmware/HELLO.bin Firmware/BD-EN.bin`. For ports run their own build and host tests.
3. Inspect screenshots at native aspect ratio. Mark sample library renders as desktop previews. Record hardware results only when measured.
4. Check `git diff --cached --stat` and review new paths. Do not stage SD dumps, profiles, credentials, personal save data, proprietary game banks or toolchains.
5. Include checksums, target, controls, launch path and rollback. Only publish to the requested account and verify the remote commit and download after pushing. Never flash an image to test a RAM build.
