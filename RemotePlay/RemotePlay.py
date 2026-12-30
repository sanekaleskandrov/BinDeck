"""Foreground-only DeckDuo game streaming host. Windows, Python 3.13+."""
import argparse
import ctypes as C
import ipaddress
import re
import secrets
import select
import socket
import ssl
import struct
import sys
import time
from contextlib import contextmanager

PORT = 43823
ACK = 1 << 63
SIZES = {b'L': (160, 90), b'H': (240, 135)}
LAN = tuple(map(ipaddress.ip_network, ('192.168.0.0/16', '172.16.0.0/12', '10.0.0.0/8')))


def private(host):
    return any(ipaddress.IPv4Address(host) in network for network in LAN)


def context(pin):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    ctx.set_ciphers('ECDHE-PSK-AES128-CBC-SHA256')
    ctx.set_ecdh_curve('prime256v1')
    ctx.options |= ssl.OP_NO_TICKET
    ctx.set_psk_server_callback(lambda identity: pin if identity == 'DeckDuo' else b'')
    return ctx


def exact(stream, n):
    data = bytearray()
    while len(data) < n:
        chunk = stream.recv(n - len(data))
        if not chunk:
            raise ConnectionError('Disconnected')
        data.extend(chunk)
    return bytes(data)


# TCA8418 matrix order. Physical scan codes work with either keyboard layout.
# The four printed direction keys are arrows. System keys are not forwarded.
SCANS = (
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 43,
    0, 42, 30, 31, 32, 33, 34, 35, 36, 37, 38, 0x148, 40, 28,
    29, 0, 0, 44, 45, 46, 47, 48, 49, 50, 0x14b, 0x150, 0x14d, 57,
)


class Keyboard:
    def __init__(self, emit):
        self.emit = emit
        self.held = set()

    def update(self, mask):
        wanted = {code for i, code in enumerate(SCANS) if code and mask & (1 << i)}
        for code in sorted(self.held - wanted, reverse=True):
            self.emit(code, False)
            self.held.remove(code)
        for code in sorted(wanted - self.held, key=lambda x: x not in (29, 42)):
            self.held.add(code)
            self.emit(code, True)

    def release(self):
        for code in tuple(self.held):
            try:
                self.emit(code, False)
            except OSError:
                pass
        self.held.clear()


def session(stream, capture, emit, active, fps):
    """Process one frame at a time. Never accept remote commands or filenames."""
    keyboard = Keyboard(emit)
    try:
        stream.settimeout(1.0)
        while active():
            started = time.monotonic()
            pixels = capture()
            if not active():
                break
            stream.sendall(b'F' + pixels)
            while True:
                mask, = struct.unpack('<Q', exact(stream, 8))
                if not active() or time.monotonic() - started > 1:
                    return
                keyboard.update(mask)
                if mask & ACK:
                    break
            time.sleep(max(0, started + 1 / fps - time.monotonic()))
    finally:
        keyboard.release()


class KeyEvent(C.Structure):
    _fields_ = [('kind', C.c_uint32), ('padding', C.c_uint32 * (C.sizeof(C.c_void_p) == 8)),
                ('vk', C.c_uint16), ('scan', C.c_uint16), ('flags', C.c_uint32),
                ('time', C.c_uint32), ('extra', C.c_size_t), ('tail', C.c_uint32 * 2)]


class Windows:
    def __init__(self):
        u, g = C.WinDLL('user32', use_last_error=True), C.WinDLL('gdi32', use_last_error=True)
        ptr, num = C.c_void_p, C.c_int
        def bind(lib, name, result, *args):
            fn = getattr(lib, name)
            fn.restype, fn.argtypes = result, args
            setattr(self, name, fn)
        bind(u, 'SetProcessDPIAware', num)
        bind(u, 'GetSystemMetrics', num, num)
        bind(u, 'GetForegroundWindow', ptr)
        bind(u, 'GetAsyncKeyState', C.c_short, num)
        bind(u, 'GetDC', ptr, ptr)
        bind(u, 'ReleaseDC', num, ptr, ptr)
        bind(u, 'SendInput', num, num, ptr, num)
        bind(g, 'CreateCompatibleDC', ptr, ptr)
        bind(g, 'CreateDIBSection', ptr, ptr, ptr, num, ptr, ptr, num)
        bind(g, 'SelectObject', ptr, ptr, ptr)
        bind(g, 'SetStretchBltMode', num, ptr, num)
        bind(g, 'StretchBlt', num, ptr, num, num, num, num, ptr, num, num, num, num, C.c_uint32)
        bind(g, 'GdiFlush', num)
        bind(g, 'DeleteObject', num, ptr)
        bind(g, 'DeleteDC', num, ptr)
        self.SetProcessDPIAware()

    def emit(self, scan, down):
        flags = 8 | (1 if scan > 255 else 0) | (0 if down else 2)
        event = KeyEvent(kind=1, scan=scan & 255, flags=flags)
        if self.SendInput(1, C.byref(event), C.sizeof(event)) != 1:
            raise OSError('Windows rejected keyboard input.')

    @contextmanager
    def screen(self, w, h):
        # A top-down RGB565 DIB avoids full-resolution copies and JPEG decoding.
        info = struct.pack('<IiiHHIIiiIIIII', 40, w, -h, 1, 16, 3, w*h*2,
                           0, 0, 0, 0, 0xf800, 0x07e0, 0x001f)
        pixels = C.c_void_p()
        src = self.GetDC(None)
        dst = self.CreateCompatibleDC(src)
        bitmap = self.CreateDIBSection(src, info, 0, C.byref(pixels), None, 0)
        old = self.SelectObject(dst, bitmap)
        try:
            if not all((src, dst, bitmap, old, pixels.value)):
                raise OSError('Cannot initialise screen capture')
            self.SetStretchBltMode(dst, 4)
            sw, sh = self.GetSystemMetrics(0), self.GetSystemMetrics(1)
            scale = min(w/sw, h/sh)
            tw, th = round(sw*scale), round(sh*scale)
            C.memset(pixels, 0, w*h*2)
            def capture():
                if not self.StretchBlt(dst, (w-tw)//2, (h-th)//2, tw, th, src, 0, 0, sw, sh, 0xcc0020):
                    raise OSError('Use borderless window mode.')
                self.GdiFlush()
                return C.string_at(pixels, w*h*2)
            yield capture
        finally:
            self.SelectObject(dst, old)
            self.DeleteObject(bitmap)
            self.DeleteDC(dst)
            self.ReleaseDC(None, src)

    def play(self, stream, fps):
        mode = exact(stream, 1)
        if mode not in SIZES:
            return
        print('Paired. Focus the game on the primary display and press F8 to share it.')
        until = time.monotonic() + 90
        while time.monotonic() < until:
            if self.GetAsyncKeyState(0x7b) < 0:
                return
            if self.GetAsyncKeyState(0x77) < 0:
                target = self.GetForegroundWindow()
                if not target:
                    return
                def active():
                    return self.GetForegroundWindow() == target and self.GetAsyncKeyState(0x7b) >= 0
                print('LIVE: primary display + keyboard. F12 or change window to stop.')
                with self.screen(*SIZES[mode]) as capture:
                    session(stream, capture, self.emit, active, fps)
                return
            stream.sendall(b'W')
            time.sleep(.07)


def serve(host, fps, app=None):
    if not private(host):
        raise SystemExit('Specify your private LAN IPv4 with --host.')
    windows = app or Windows()
    pin = f'{secrets.randbelow(10**10):010d}'
    tls = context(pin.encode('ascii'))
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as discovery, socket.socket() as listener:
        discovery.bind(('', PORT))
        listener.bind((host, PORT))
        listener.listen(1)
        name = 'DeckApps | 2 on Cardputer' if app else 'Remote Play | 6 on Cardputer'
        print(f'DeckDuo {name} | {host} | code: {pin[:5]} {pin[5:]}')
        print('G0 to disconnect.' if app else 'F8 starts screen sharing in your game. G0 / F12 ends it. Ctrl+C cancels.', flush=True)
        expires, attempts = time.monotonic() + 300, 0
        while attempts < 3 and time.monotonic() < expires:
            ready, _, _ = select.select([discovery, listener], [], [], .25)
            if discovery in ready:
                msg, addr = discovery.recvfrom(64)
                if private(addr[0]) and re.fullmatch(rb'DECKPLAY1 [0-9a-f]{8}', msg):
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
                        route.connect(addr)
                        if route.getsockname()[0] == host:
                            discovery.sendto(msg+b' OK', addr)
            if listener not in ready:
                continue
            client, addr = listener.accept()
            with client:
                if not private(addr[0]):
                    continue
                client.settimeout(6)
                client.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                try:
                    secure = tls.wrap_socket(client, server_side=True)
                except OSError:
                    attempts += 1
                    print('Could not pair. Check the code.')
                    continue
                with secure:
                    windows.play(secure, fps)
                    secure.sendall(b'X')
                return
        print('Code expired. Restart to generate a new one.')


if __name__ == '__main__':
    if sys.platform != 'win32' or not getattr(ssl, 'HAS_PSK', False):
        raise SystemExit('Use Windows with Python 3.13+ and OpenSSL PSK support.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', help='Private LAN IPv4 of the PC')
    parser.add_argument('--fps', type=int, choices=range(5, 31), default=20)
    args = parser.parse_args()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            if not args.host:
                s.connect(('192.0.2.1', 9))
            serve(args.host or s.getsockname()[0], args.fps)
    except KeyboardInterrupt:
        print('Stopped.')
    except OSError as exc:
        print('Remote Play stopped:', exc)
