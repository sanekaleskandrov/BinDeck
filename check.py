"""Offline check of the conventional two-region BinDeck RAM app profile."""
from pathlib import Path
import hashlib, struct, sys

def check(data):
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(80 <= len(data) <= 0x5c000 and len(data)%16 == 0, 'size')
    magic, count, _, _, entry = struct.unpack_from('<4BI', data)
    require(magic == 233 and 1 <= count <= 16 and data[12:14] == b'\x09\0', 'ESP32-S3 header')
    require(data[23] == 1 and hashlib.sha256(data[:-32]).digest() == data[-32:], 'SHA-256')
    ranges = []
    cursor, checksum, executable = 24, 0xef, False
    for _ in range(count):
        require(cursor+8 <= len(data)-33, 'truncated segment header')
        addr, size = struct.unpack_from('<II',data,cursor)
        cursor += 8
        require(size and (addr|size)%4 == 0 and cursor+size <= len(data)-33, 'segment size')
        if 0x40374000 <= addr < addr+size <= 0x403cb700:
            executable |= addr <= entry < addr+size
            addr -= 0x6f0000
        else:
            require(0x3fc88000 <= addr < addr+size <= 0x3fcdb700, 'DRAM bounds')
        require(all(addr+size <= lo or addr >= hi for lo,hi in ranges), 'SRAM overlap')
        ranges.append((addr,addr+size))
        for value in data[cursor:cursor+size]:
            checksum ^= value
        cursor += size
    require(entry%4 == 0 and executable, 'entry')
    require(33 <= len(data)-cursor <= 48 and checksum == data[-33], 'checksum or padding')
    return entry

if __name__ == '__main__':
    if not sys.argv[1:]:
        sys.exit('Usage: python check.py APP.bin [APP.bin ...]')
    for name in sys.argv[1:]:
        data = Path(name).read_bytes()
        print(name, hex(check(data)), len(data), hashlib.sha256(data).hexdigest())
