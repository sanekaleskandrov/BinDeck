# Cardputer ADV media

[Русский](README.ru.md) · [Firmware update](../DECKDUO.md) · [Gameplay chapters](https://sanekaleskandrov.github.io/screenshots/#video)

Put files in `/MEDIA` on a FAT32 card and press **7** in DeckDuo. Without
that folder the browser starts at the card root. It lists up to 128 matching
entries per folder using short FAT names (8.3). Use `.JPG` for photos.

- **W/S** select, **Enter** opens, **R** rescans.
- **Space** or **Enter** pauses/resumes. **A/D** switches files.
- **Backspace** closes the file, goes up one folder or exits at the root.
- **M** mutes/unmutes. **−/+** adjusts volume, including menu sounds.

Supports MP3, baseline JPEG, PNG, uncompressed 24/32-bit BMP, animated GIF
and prepared MP4 video. Pictures scale to fit. Use 240 × 135 for fast loading.
Opening a file releases Wi-Fi memory.

## Prepare videos

Use MP4 containing MJPEG and optional MP3 audio. **H.264/AAC needs conversion**.
Download [convert_video.py](convert_video.py) and run on a PC with Python 3.11+
and FFmpeg (or install `python -m pip install imageio-ffmpeg`):

```shell
python convert_video.py "My video.mp4" CLIP.MP4
```

Copy `CLIP.MP4` to `/MEDIA`. Output: up to 240 × 134, 10 fps, 22.05 kHz mono.
Portrait clips rotate clockwise without cropping or stretching. Landscape clips
stay horizontal. Reconvert older letterboxed clips from the original source.
[Download ten ready-to-play clips](https://github.com/sanekaleskandrov/BinDeck/releases/download/v0.2.0-beta.5/DeckDuo-Cardputer-Media.zip).
Decoding tested on desktop; device frame rate and speaker output pending.

Decoders: [minimp3](https://github.com/lieff/minimp3) (CC0),
[TJpgDec](https://github.com/Bodmer/TJpg_Decoder) (ChaN, 2021) and
[pngle](https://github.com/kikuchan/pngle) ([MIT](PNGLE-LICENSE.txt)).
