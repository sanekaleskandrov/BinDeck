"""Loopback only: synthetic display and a recording keyboard, no system input."""
import socket
import ssl
import struct
from concurrent.futures import ThreadPoolExecutor
import RemotePlay as rp


def check(mode, wrong=False):
    events = []
    pin = b'1234567890'
    w, h = rp.SIZES[mode]
    pixels = b'\x00\xf8\xe0\x07' * (w*h//2)
    server, client = socket.socketpair()
    server.settimeout(3)
    client.settimeout(3)

    def run():
        try:
            with rp.context(pin).wrap_socket(server, server_side=True) as tls:
                assert rp.exact(tls, 1) == mode
                rp.session(tls, lambda: pixels, lambda k, down: events.append((k, down)), lambda: True, 30)
        except OSError:
            return

    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE  # PSK-only suite; no X.509 peer.
    ctx.set_ciphers('ECDHE-PSK-AES128-CBC-SHA256')
    ctx.set_psk_client_callback(lambda hint: ('DeckDuo', b'0000000000' if wrong else pin))
    with ThreadPoolExecutor(1) as pool:
        task = pool.submit(run)
        try:
            with ctx.wrap_socket(client) as tls:
                assert not wrong
                tls.sendall(mode)
                for mask in [1 << 16 | 1 << 55, 1 << 16]:
                    assert rp.exact(tls, len(pixels)+1) == b'F' + pixels
                    packet = struct.pack('<Q', mask | rp.ACK)
                    tls.sendall(packet[:3])
                    tls.sendall(packet[3:])
                assert rp.exact(tls, len(pixels)+1) == b'F' + pixels
        except OSError:
            if not wrong:
                raise
        task.result()
    assert events == ([] if wrong else [(17, True), (57, True), (57, False), (17, False)])


if __name__ == '__main__':
    check(b'L', wrong=True)
    for mode in rp.SIZES:
        check(mode)
    print('PASS: incorrect PIN rejected, both frame sizes, simultaneous keys, release on disconnect')
