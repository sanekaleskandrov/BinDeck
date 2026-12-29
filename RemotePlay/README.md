# DeckDuo Remote Play for Windows

**English** · [Русский](README.ru.md) · [BinDeck](../)

Stream the primary display to a Cardputer ADV and control a running game with
its keyboard. This requires the DeckDuo development firmware with the **6 PC**
tab. The standalone BinDeck RAM launcher has no streaming client.

1. Connect the PC and Cardputer to the same private LAN. Run the game on the
   primary monitor, preferably in borderless windowed mode.
2. With Windows and Python 3.13+ (OpenSSL PSK support), download
   [RemotePlay.py](RemotePlay.py) and [Start-RemotePlay.cmd](Start-RemotePlay.cmd)
   into one directory. Open the CMD file. No extra Python packages are needed.
3. On the handheld press **6**, enter the ten digits shown on the PC and
   press **Enter**. **A/D** chooses fast (160 × 90 scaled up) or native
   (240 × 135) before connecting. **Backspace** deletes a digit or leaves.
4. Focus the PC game and tap **F8** to start sharing the **entire primary display**.
   WASD, arrows, letters, digits, Shift, Ctrl, Enter, Space and Esc go to that window.
   Use **G0** on the handheld or **F12** on the PC to disconnect. Switching to
   another window stops the session. Restart the helper for a fresh code.

Discovery uses UDP 43823. Video and key states share a TLS 1.2 connection on
TCP 43823 with a one-session pre-shared key. The host stops after three failed
attempts or five minutes without a connection. Allow private LAN traffic in
Windows Firewall. For multiple network adapters try
`python RemotePlay.py --host 192.168.1.25 --fps 15` with your own LAN address.

Audio stays on the PC. Games that require raw hardware input or exclusive
fullscreen may not work. The frame rate is limited by capture and Wi-Fi.
`python test_stream.py` checks both frame sizes, authentication and key release
on loopback with synthetic input. Real-device latency has not been measured.
