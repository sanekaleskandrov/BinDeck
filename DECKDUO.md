# DeckDuo 0.2.0-beta.9 · Cardputer ADV

[Русский](DECKDUO.ru.md) · [Download firmware](https://github.com/sanekaleskandrov/BinDeck/releases/tag/v0.2.0-beta.9) · [Try the menu](https://sanekaleskandrov.github.io/screenshots/)

**Beta 9: images and video in the Wi-Fi browser.** Connect with **3**, press **8**, type an address
like `example.org` or a DuckDuckGo Lite query, then press **Enter**.
With an empty address bar press **Tab → Enter** for the [test page](https://sanekaleskandrov.github.io/mini/).
Press **I → Enter** for the image, **Backspace** to return and **D → Enter** for a four-second clip.

![Browser address bar](screens/web-en.png)

![Image preview](screens/web-picture-en.png)

- **Shift+Tab** switches EN/Russian input; **Tab** clears the address bar or cycles shortcuts if empty.
- **I** selects the next image or embedded video, **Enter** opens it full screen.
- **W/S** scroll, **Q/E** page, **A/D** select links, **Enter** opens.
- **Space** starts a new address or search, **L** edits the URL, **R** reloads.
- **Backspace** deletes, cancels a transfer or goes back. Up to five previous
  URLs stay in RAM until you exit with **Esc** (top left key).

Reads UTF-8 HTML and text over HTTP or HTTPS (default). `+` next to the line
count means only part of the page loaded. No JavaScript, forms or sign-ins.
Media requires a FAT32 microSD. One visible same-origin thumbnail loads automatically
(up to 512 KiB). Open external images manually. Supports baseline JPEG, PNG, BMP and GIF
up to 2 MiB. Direct MP4 files up to 12 MiB with MJPEG and optional MP3 are downloaded
before playback. The temporary file is removed afterwards. No H.264, streaming or YouTube.

**Live store.** New games, icons, backgrounds and screenshots no longer need a firmware build.
Press **4** or refresh the store with **R**. Artwork is cached in `/DECKSHOP/ART` on microSD.
The last downloaded catalogue is available offline. Online startup refreshes installed game cards.
[Add a game to the repository](https://github.com/sanekaleskandrov/Cardputer-Ports/blob/main/store/LIVE.md).

Select [POSTAL Plus](screens/store-postal.png) and press **Enter** twice to install. Data goes in `/Games/P1`. Existing `GAME.SAV`
progress is preserved. Watch **7 → POSTAL.MP4** from the media archive.

Also available: [Wheelie Challenge](screens/store-wc.png),
[FR Legends](screens/store-frl.png) and [Geometry Dash](screens/store-gd.png).
DeckDuo installs `WC169.PAK` and `FRL217.PAK` in `/Firmware` and GD data in `/GDADV`.
Geometry Dash plays optional music from the card; tracks aren't bundled.

## Update an existing installation

[Device compatibility and board porting](https://sanekaleskandrov.github.io/devices/) · [Report a bug](https://github.com/sanekaleskandrov/BinDeck/issues/new?template=bug.yml)

`DeckDuo.bin` is an ESP32-S3 application image for the **8 MiB M5Stack Cardputer ADV**.
It updates an existing DeckDuo installation. Blank devices also need a bootloader
and partition table. Copying this file onto a card does not install firmware.

Check that the device label says **K132-Adv**. K132 and K132-V11 use different
keyboard and audio hardware. After step 1 run the [offline Python 3 check](check_update.py):

```sh
python check_update.py --board K132-Adv DeckDuo.bin backup.bin
```

Use a fresh full flash backup from this device. The script checks the beta 9
release hash, reference partition layout, OTA selection and installed app header.
It relies on the model you enter, does not contact the board and writes nothing.
Do not proceed on `STOP`. Keep your backup private.

1. Check the SHA-256 against `SHA256SUMS.txt`. Eject the card from Windows,
   exit USB storage mode and make a full flash backup.
2. Check the partition table and active slot in your backup. This release
   targets an already bootable `deckdu` (`ota_1`) partition of size `0x160000`
   at `0x630000`. Do not use that offset on another layout.
3. Update just that slot with your existing loader. Never write the image at
   address `0` or erase the entire chip. It is not a RAM game.
4. Insert a FAT32 microSD. Choose your language, time and a 2.4 GHz Wi-Fi
   network or offline mode. Press **5** to revisit setup.

## Controls

**W/S** scroll through `/Firmware` with full-screen game backgrounds.
**Enter** verifies and starts the game. **A/D** switch sections, **1** returns
to games, and **R** rescans. `GD-RAM.bin` is a separate game. No level installer
is built into the firmware.

- **3** — Wi-Fi. The device stores the profile locally.
- **4** — [Game Store](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store).
  Select a game and press **Enter** twice. GitHub is the default source.
  **R** retries transfers, **D** enables optional LAN transfers via DeckData.
  Existing saves stay on the card.
- **6** — [Remote Play for Windows](RemotePlay/). Extract `RemotePlay-Windows.zip`
  on the PC. Requires Python 3.13+ with OpenSSL PSK support.
- **7** — [Media player](Media/). **M** mutes UI sounds and playback. **−/+** changes volume.

![Media browser](screens/media.png)

Extract `DeckDuo-Cardputer-Media.zip` at the root of the microSD for the launcher,
intro and eight individual game clips. Use the converter for ordinary H.264 videos.

Build, ESP32-S3 image, desktop menu navigation, store fixtures and PC-to-PC
stream tests passed. Boot, Wi-Fi, large transfers and RAM handoff still need
verification on the handheld.
