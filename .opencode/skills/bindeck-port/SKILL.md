---
name: bindeck-port
description: Port an existing game loop to a Cardputer ADV ESP32-S3 RAM application, including controls, memory layout and offline asset streaming.
---

1. Read `PORTING.md`, `example/hello.c`, `example/app.ld` and `loader/image.h` from the repository root. Confirm the board is K132-Adv.
2. Build `python build.py --hello` as a baseline. Preserve this sample when creating a separate target. Keep the desktop simulation independent of I/O.
3. Establish fixed-step input and one visible scene before streaming. Keep `paint` free of simulation updates. Feed the watchdog in long loops.
4. Measure IRAM, DRAM, BSS and stack. Check aliasing by subtracting `0x6f0000` from IRAM. Generate indexed sector-aligned assets offline.
5. Run deterministic host input and bad-data tests. Run `python check.py <image>` for ordinary RAM images. Report the memory budget and distinguish host, USB and SD evidence.
