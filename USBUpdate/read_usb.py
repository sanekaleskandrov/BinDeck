"""Use esptool's sector checksum verification with a bounded USB receive queue."""
import esptool
import hashlib
import struct
from pathlib import Path
import sys

def read_flash(device,offset,size):
    # Limit both the SLIP frame and the number of unacknowledged frames.
    # Reducing the requested length alone leaves esptool's 4096-byte frames.
    device.check_command('read flash',device.ESP_READ_FLASH,
                         struct.pack('<IIII',offset,size,1024,1))
    data=bytearray()
    while len(data)<size:
        packet=device.read()
        if len(packet)!=min(1024,size-len(data)):
            raise IOError('Short USB frame')
        data.extend(packet)
        device.write(struct.pack('<I',len(data)))
    if device.read()!=hashlib.md5(data).digest():
        raise IOError('USB block checksum mismatch')
    return data


def bounded_read(device, offset, length, progress_fn=None):
    target=Path(sys.argv[-1]).with_suffix('.part')
    buf=bytearray(target.read_bytes()) if target.exists() else bytearray()
    if len(buf)%4096 or len(buf)>length:
        raise ValueError('Bad checkpoint')
    device._port.set_buffer_size(rx_size=131072,tx_size=65536)
    while len(buf)<length:
        size=min(65536,length-len(buf))
        sector=read_flash(device,offset+len(buf),size)
        if len(sector)!=size:
            raise IOError('Short sector')
        buf.extend(sector)
        if len(buf)%65536==0 or len(buf)==length:
            with target.open('ab') as checkpoint:
                checkpoint.write(buf[checkpoint.tell():])
        if progress_fn and (len(buf)%262144==0 or len(buf)==length):
            progress_fn(len(buf),length)
    if hashlib.md5(buf).hexdigest()!=device.flash_md5sum(offset,length).lower():
        raise IOError('Flash does not match reconstructed backup')
    target.unlink()
    return bytes(buf)


esptool.ESPLoader.read_flash=bounded_read
esptool.main(sys.argv[1:])
