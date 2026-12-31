# BinDeck · Cardputer ADV

**English** · [Русский](README.ru.md)

[DeckDuo beta 18: download firmware](https://github.com/sanekaleskandrov/BinDeck/releases/tag/v0.2.0-beta.18) · [Apps channel](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/apps) · [USB updater](USBUpdate/)

[DeckDuo 0.2.0-beta.9](DECKDUO.md) · [Interactive menu and gameplay](https://sanekaleskandrov.github.io/screenshots/) · [Media](Media/) · [Windows Remote Play](RemotePlay/)

[Device compatibility and board porting](https://sanekaleskandrov.github.io/devices/) · [Check beta 9](check_update.py) · [Report a bug](https://github.com/sanekaleskandrov/BinDeck/issues/new?template=bug.yml)

An English microSD launcher for **M5Stack Cardputer ADV (K132-Adv)**. Browse
ESP32-S3 RAM apps with the keyboard, check the selected image, then start
it in SRAM. No Wi-Fi, desktop service, or messaging accounts required.

| GTA San Andreas | GTA Vice City |
|---|---|
| ![Home screen](screens/deckduo.png) | ![Selecting Vice City](screens/home-vc.png) |

Desktop renders of the **DeckDuo development build**, enlarged 3×.
[Verification](screens/deck-verify.png) · [Empty card](screens/deck-empty.png) ·
[Integrity failure](screens/deck-error.png). The standalone v0.1.0 download
uses the [older file list](screens/library.png).

## DeckDuo · First run

| Language | Time zone |
|---|---|
| ![First-run language selection](screens/language.png) | ![Network clock](screens/clock.png) |
| **Manual clock** | **Wi-Fi** |
| ![Manual time](screens/manual.png) | ![Network choices](screens/wifi.png) |

These screenshots are desktop renders. [Russian home screen](screens/home-ru.png)

In the DeckDuo development build, choose English or Russian, time and Wi-Fi.
Use **W/S** to select a row, **A/D** to edit, **Enter** to continue and
**Backspace** to return. **Space + A/D** changes the UTC offset by 15 minutes.
You can skip Wi-Fi. Manual time restarts at the saved value after a power loss.
Press **5** on the home screen to reopen setup. Updated SA-STATE, BRM-RAM,
Signal Grid and VC3D follow the language at launch. GD runs as a separate RAM game.

## DeckDuo · Remote Play

| Remote Play tab | Windows pairing |
|---|---|
| ![PC tab selected](screens/remote-home.png) | ![Remote Play setup on the PC renderer](screens/remote.png) |

Press **6** to stream a Windows game over your home network. Start the
[Windows host](RemotePlay/), enter the temporary code on the Cardputer,
then press **F8** in the game. Use **G0** or **F12** to disconnect.
The host requires the DeckDuo development firmware.

## DeckDuo · Game Store

| Pizzeria Simulator on the home screen | Store card |
|---|---|
| ![Pizzeria Simulator ready to launch](screens/ffps-home.png) | [![Pizzeria Simulator in the store](screens/ffps-store.png)](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/games/FFPS) |
| **GitHub catalogue · 23 games** | **Applications · 2** |
| ![Current game catalogue](screens/store.png) | [![Telegram with test messages](https://raw.githubusercontent.com/sanekaleskandrov/Cardputer-Ports/main/store/v2/apps/screens/telegram.png)](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/apps) |
| **GTA San Andreas** | **Buckshot Roulette** |
| ![SA-STATE installation](screens/san-andreas.png) | ![BRM installation](screens/roulette.png) |
| **GTA Vice City** | **Pairing with DeckData** |
| [![VC3D installation](screens/vice.png)](https://github.com/sanekaleskandrov/Vice-City-Cardputer-ADV) | ![Pairing example](screens/pair.png) |
| **Downloading and verifying** | **Ready to launch** |
| ![Data progress](screens/downloading.png) | ![Install complete](screens/installed.png) |

These desktop captures use a sample card. Press **1** for games, **2** for apps,
**3** for Wi-Fi and **4** for the [Game Store](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store).
In the store, press **R** to refresh, select with **W/S** and press **Enter**
twice to install. On the home screen, **W/S** selects a game and **Enter** launches it.
[Recent releases and gameplay screenshots](https://sanekaleskandrov.github.io/screenshots/#game-ffps).
On a game's page use **A/D** to browse the screenshots, **Space** for
[full screen](screens/gallery.png) and **Backspace** to return.
**GET** installs a RAM app on microSD, **ON SD** marks an existing file,
and **Local** protects an unrecognised or newer image. Recognised official games
update automatically at startup and on refresh. Forks are marked **Community**.
In the catalogue **A** selects GitHub only (default). Missing files are resolved
through the [GitHub source list](https://github.com/sanekaleskandrov/Cardputer-Ports/blob/main/store/GITHUB.md).
**D** enables [DeckData](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store) for PC transfers. BinDeck
opens installed apps directly from home. The standalone **BD-EN.bin** below is the offline library.

## Try the English build

1. Download [BD-EN.bin](Firmware/BD-EN.bin) and optionally [HELLO.bin](Firmware/HELLO.bin).
   Copy them into `/Firmware` on a FAT32 SDHC/SDXC card. Keep the filenames.
2. Eject the card cleanly. In a compatible legacy RAM launcher select
   **BD-EN.bin** and press **Enter** twice. DeckDuo 0.2 can launch HELLO directly.
   The same image can be started from the ESP32-S3 ROM downloader with
   `python -m esptool --chip esp32s3 --port PORT --no-stub load-ram Firmware/BD-EN.bin`.
3. Use **W/S** to move, **A/D** to jump four entries, **Enter** to inspect,
   **Enter** again to run, **Backspace** to cancel, **R** to rescan.
   Try **HELLO.bin**, then use **A/D** to move the block.

This is a RAM application, not an installer or a replacement for the
DeckDuo boot partition. Power cycling restores your normal startup.
The loader only reads the SD card. It lists compatible headers among the
first 100 `.bin` entries in `/Firmware`, skips itself and flash apps,
and checks segments, entry point, checksum and SHA-256 before jumping.
Integrity checks do not authenticate the publisher. Run trusted apps only.

## Build and test

Python 3.10+, `pip install esptool==5.7.0 pillow`, ESP-IDF **v5.5.2** source
tree and Espressif Xtensa **14.2.0_20241119** tools. Set `IDF_PATH` to
the IDF root and put `xtensa-esp32s3-elf-gcc` and `objcopy` on PATH
(or set `CROSS_COMPILE` to the full tool prefix including the final `-`).
Use a C compiler for the preview (`CC` defaults to `cc`). Tested on Windows.

```shell
python build.py --preview
python build.py --hello
python build.py
python check.py Firmware/HELLO.bin Firmware/BD-EN.bin
```

`--preview` checks menu transitions and regenerates the screenshots.
`build.py` places the resident loader above the app's RAM window, then
embeds it in a small relocation stage. It never opens a serial port.
The two images passed desktop image checks. Hardware execution of this
English build is pending.

## Develop

- [Write your first RAM port](PORTING.md) · [Руководство на русском](PORTING.ru.md)
- [Porting skill](.opencode/skills/bindeck-port/SKILL.md) · [Release skill](.opencode/skills/bindeck-release/SKILL.md)
- [Cardputer ports](https://github.com/sanekaleskandrov/Cardputer-Ports) · [reVC-ADV fork](https://github.com/sanekaleskandrov/reVC-ADV/tree/cardputer-adv/Cardputer)

Board drivers, FAT reader and image parser come from the Cardputer ADV
project snapshots. Window handlers are extracted at build time from
Espressif's [ESP-IDF](https://github.com/espressif/esp-idf/tree/v5.5.2/components/xtensa).
