# DeckDuo USB Update · Windows

For **K132-Adv with DeckDuo beta 14 or newer running in the `deckdu` slot** and the
matching 8 MiB Bruce/DeckDuo layout. This is an updater, not a first install.
The [app channel](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/apps)
also delivers the browser separately over Wi-Fi.

Open PowerShell in this directory. Use Python 3.12. Substitute your own port
and serial number from `list_ports` below. Disconnect USB disks and exit
SD mass-storage mode. Leave DeckDuo at Home after Wi-Fi sync.

```powershell
python -m pip install "esptool==4.14.0" cryptography pyserial
python -m serial.tools.list_ports -v
python USBUpdate.py --port COMx --serial XX:XX:XX:XX:XX:XX --status
python USBUpdate.py --port COMx --serial XX:XX:XX:XX:XX:XX --watch
```

`--status` reports the beta, app count and executing browser module (`0` =
ROM fallback). `--watch` checks hourly while the window stays open. Ctrl+C
stops monitoring. Without a flag, an available update starts immediately.
Installation restarts the **Cardputer**. The updater verifies the signed
release and a full flash backup before writing only the `deckdu` partition.
Keep `../Cardputer-Backups` private. Do not disconnect the board during a write.

## По-русски

Для **Cardputer ADV K132-Adv с установленной beta 14 или новее** и разметкой Bruce/DeckDuo
на 8 МиБ. Скачай всю папку `USBUpdate`, открой в ней PowerShell. В командах
выше подставь порт и серийный номер из `list_ports`. Выйди из режима
USB-накопителя, отключи съёмные диски и оставь устройство в главном меню.

`--status` показывает номер сборки, число приложений и версию работающего
браузера (`0` — встроенный). `--watch` проверяет обновления раз в час, пока
окно открыто. Ctrl+C останавливает наблюдение. Без флага доступное обновление
запускается сразу. Cardputer перезагрузится. Перед записью в `deckdu`
проверяются подпись, модель по заданному профилю, разметка и полная копия
памяти. Не отключай устройство во время записи. В `../Cardputer-Backups`
могут быть личные данные.
