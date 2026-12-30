"""Read-only preflight for this local DeckDuo beta 14 build on Cardputer ADV."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
import zlib


BOARD = "K132-Adv"
VERSION = "0.2.0-beta.14"
IMAGE_SHA256 = "bd8ffeafa233a1ddd295b47516751d914014266d7cb47db3c1d9ce06f08c26e9"
# The reference table has exactly two OTA apps. Match the entire partition
# sector before interpreting its offsets or the OTA sequence numbers.
TABLE_SHA256 = "69616eac05aac618eada7167765302982cf03ecbfbb6b066bced742253d0c73a"
OFFSET, CAPACITY = 0x630000, 0x160000


def check(board, image, backup,version=VERSION,digest=IMAGE_SHA256):
    if board.lower() != BOARD.lower():
        raise ValueError("This release is for K132-Adv only. Check the printed model.")
    if len(image) > CAPACITY or sha256(image).hexdigest() != digest or sha256(image[:-32]).digest()!=image[-32:]:
        raise ValueError(f"Expected DeckDuo {version} (SHA-256 mismatch).")
    if image[48:80].rstrip(b'\0') != version.encode() or image[80:112].rstrip(b'\0') != b'DeckDuo':
        raise ValueError("Unexpected application or version.")
    if len(backup) != 8 * 1024**2:
        raise ValueError("Expected a complete 8 MiB flash backup.")
    if sha256(backup[0x8000:0x9000]).hexdigest() != TABLE_SHA256:
        raise ValueError("Unrecognized partition layout. Do not assume the ADV slot address.")
    # Require consistent selection even if one redundant OTA record is erased.
    sequences = []
    for pos in (0xE000, 0xF000):
        record = backup[pos:pos+32]
        if record == b'\xff' * 32:
            continue
        seq, state, crc = struct.unpack('<I20xII', record)
        if (seq in (0, 0xffffffff) or state not in (2, 0xffffffff)
                or crc != zlib.crc32(record[:4], 0xffffffff)):
            raise ValueError("Invalid or unconfirmed OTA record.")
        sequences.append(seq)
    if not sequences or (max(sequences)-1) % 2 != 1:
        raise ValueError("OTA metadata does not select deckdu (ota_1).")
    header = backup[OFFSET:OFFSET+112]
    if (header[0] != 0xe9 or header[12:14] != b'\x09\x00'
            or header[32:36] != b'\x32\x54\xcd\xab'
            or header[80:112].split(b'\0')[0] not in (b'deck_duo', b'DeckDuo')):
        raise ValueError("No recognized ESP32-S3 DeckDuo app in the selected slot.")
    return CAPACITY - len(image)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--board', required=True, help="Model printed on the board, e.g. K132-Adv")
    parser.add_argument('image', type=Path, help="Release DeckDuo.bin")
    parser.add_argument('backup', type=Path, help="Fresh, full flash backup from that same device")
    args = parser.parse_args()
    try:
        if args.image.stat().st_size > CAPACITY or args.backup.stat().st_size != 8 * 1024**2:
            raise ValueError("Check file order and sizes: app first, full 8 MiB backup second.")
        space = check(args.board, args.image.read_bytes(), args.backup.read_bytes())
    except (OSError, ValueError) as error:
        parser.exit(1, f"STOP: {error}\n")
    print(f"Matched {VERSION}, reference layout and OTA selection: deckdu, {space} bytes spare.")
    print("Model is user-supplied. No device was probed or written.")
