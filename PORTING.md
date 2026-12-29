# From a game loop to a BinDeck RAM image

Target: **Cardputer ADV**, ESP32-S3, 240×135 RGB565, FAT32 microSD, no PSRAM.
Start from code and data you can use. Keep the device-specific layer small:
desktop tests should exercise the same simulation as the board.

## 1. Get one frame running

Build the [sample](example/hello.c) using `python build.py --hello` and run
`python check.py Firmware/HELLO.bin`. Copy just this file to `/Firmware`.
Select it in BinDeck and verify A/D move a mint block. The example is a
freestanding C app. `loader/entry.S` installs the stack and interrupt
vectors; `deck_boot` clears BSS and initializes the board. There is no
Arduino `setup()`, FreeRTOS scheduler or implicit C++ initialization here.

## 2. Add a simulation step

Change `example/hello.c` in a working copy. Put state outside `paint()`.
For example, replace the two movement branches with:

```c
static int direction = 1;
if(k=='A') direction=-1;
if(k=='D') direction=1;
x+=direction*2;
if(x<=0 || x>=224) direction=-direction;
draw(false);
ets_delay_us(16000);
```

Remove the old idle `else` and the duplicate `draw(false)` at the end of
the loop. Keep `feed()` and Backspace. This exercise moves once per redraw;
for a real port measure elapsed time, cap long stalls and advance
`step(input,dt)` at fixed intervals. Read input once per iteration:
`key()` returns **press events**, not a held-key bitmask. For continuous
input track press and release events in the TCA8418 FIFO.

## 3. Budget physical RAM

The [linker script](example/app.ld) starts instructions at `0x40374000`.
Use IRAM below `0x403cb700`, DRAM from `0x3fc88000` to below `0x3fcdb700`.
Subtract `0x6f0000` from IRAM addresses before comparing physical ranges.
Segments and entry are 4-byte aligned; entry must land in executable code.
The entire image is limited to `0x5c000` bytes. `NOLOAD` BSS still costs
SRAM at runtime. Inspect `xtensa-esp32s3-elf-size -A app.elf`.

A full RGB565 framebuffer costs 64,800 bytes; the sample uses a 480-byte
scanline. `paint()` runs **135 times per draw**, so never advance physics,
poll keys, or stream assets inside it. Add a framebuffer only if needed.

## 4. Stream larger assets

Generate assets offline. Put the executable in `/Firmware` and data in
`/Games/MyPort/`. Define a small header with magic, version, record count
and byte offsets. Align large records to 512-byte sectors. Validate lengths
before reads, cache nearby records and show which file failed. The supplied
`fat.h` scanner is specialized to `/Firmware/*.bin`; generalize its folder
and extension checks in your port before loading `/Games` files. Start
read-only. Keep saves and private configuration out of release archives.

## 5. Verify the handoff

1. Test the simulation on desktop with deterministic input. Exercise
   missing and truncated data and leaving/re-entering a scene.
2. Build the image, run `check.py` and `python -m esptool --chip esp32s3 image-info Firmware/HELLO.bin`.
   The desktop checker targets the ordinary IRAM/DRAM profile. The device
   additionally checks chip revision and supports RTC memory.
3. Try the app through BinDeck. Record board revision, first frame time,
   input, rendering and card errors. A ROM `load-ram` test alone does not
   exercise the SD launch path. Label host renders separately.
4. Publish sources and a file manifest. Keep personally supplied assets
   local; document how to generate them. Use a real upstream fork when
   you inherit source history.

See [the ports collection](https://github.com/sanekaleskandrov/Cardputer-Ports)
for examples of separate asset converters and host tests.
