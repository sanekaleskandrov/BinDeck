# BinDeck · Cardputer ADV

[English](README.md) · **Русский**

[Скачать прошивку DeckDuo beta 18](https://github.com/sanekaleskandrov/BinDeck/releases/tag/v0.2.0-beta.18) · [Канал приложений](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/apps) · [Обновление по USB](USBUpdate/)

[DeckDuo 0.2.0-beta.9](DECKDUO.ru.md) · [Интерактивное меню и геймплей](https://sanekaleskandrov.github.io/ru/screenshots/) · [Медиа](Media/README.ru.md) · [Remote Play для Windows](RemotePlay/README.ru.md)

[Устройства и портирование](https://sanekaleskandrov.github.io/ru/devices/) · [Проверка beta 9](check_update.py) · [Сообщить об ошибке](https://github.com/sanekaleskandrov/BinDeck/issues/new?template=bug_ru.yml)

BinDeck — англоязычный лаунчер для **M5Stack Cardputer ADV (K132-Adv)**.
Он читает приложения ESP32-S3 с microSD, проверяет выбранный файл и запускает
его в оперативной памяти. Для запуска не нужны Wi-Fi, компьютер или аккаунт.

| GTA San Andreas | GTA Vice City |
|---|---|
| ![Игры в DeckDuo](screens/home-ru.png) | ![Выбор Vice City](screens/ru-home-vc.png) |

Кадры **тестовой сборки DeckDuo** получены на ПК и увеличены втрое.
[Проверка образа](screens/deck-verify.png) · [Пустая карта](screens/deck-empty.png) ·
[Ошибка целостности](screens/deck-error.png). В отдельном релизе v0.1.0
остался [прежний список файлов](screens/library.png).

## DeckDuo · Первая настройка

| Язык меню и игр | Часы и часовой пояс |
|---|---|
| ![Выбор языка](screens/language.png) | ![Синхронизация по Wi-Fi](screens/clock.png) |
| **Ручная настройка** | **Подключение** |
| ![Настройка часов](screens/manual.png) | ![Выбор сети](screens/wifi.png) |

Кадры тестовой сборки на ПК. При первом запуске выбери язык, время и сеть.
**W/S** выбирают строку, **A/D** меняют значение, **Enter** подтверждает,
**Backspace** возвращает назад. **Пробел + A/D** меняет смещение UTC на 15 минут.
Можно пропустить Wi-Fi и выставить часы вручную. После отключения питания
ручные часы начинают отсчёт с заданного значения. Чтобы повторить настройку,
нажми **5** в главном меню. Язык автоматически подхватывают новые сборки
SA-STATE, BRM-RAM, Signal Grid и VC3D. GD запускается как отдельная RAM-игра.

## DeckDuo · Remote Play

| Игры с ПК | Код подключения |
|---|---|
| ![Вкладка Remote Play](screens/remote-home.png) | ![Ввод кода](screens/remote-ru.png) |

Нажми **6** для трансляции игры с Windows. Запусти [приложение на ПК](RemotePlay/README.ru.md),
введи одноразовый код на Cardputer и нажми **F8** в окне игры.
**G0** или **F12** завершает сеанс. На снимках — тестовая сборка DeckDuo на ПК.

## DeckDuo · Магазин игр

| Pizzeria Simulator на главном экране | Карточка в магазине |
|---|---|
| ![Pizzeria Simulator готова к запуску](screens/ffps-home.png) | [![Pizzeria Simulator в магазине](screens/ffps-store.png)](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/games/FFPS) |
| **Каталог с GitHub · 23 игры** | **Приложения · 2** |
| ![Актуальный список игр](screens/store-ru.png) | [![Telegram с тестовыми сообщениями](https://raw.githubusercontent.com/sanekaleskandrov/Cardputer-Ports/main/store/v2/apps/screens/telegram.png)](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/apps) |
| **GTA San Andreas** | **Buckshot Roulette** |
| ![Установка SA-STATE](screens/sa-ru.png) | ![Установка BRM](screens/roulette.png) |
| **GTA Vice City** | **Привязка DeckData** |
| [![Установка VC3D](screens/vice.png)](https://github.com/sanekaleskandrov/Vice-City-Cardputer-ADV/blob/main/README.ru.md) | ![Пример кода](screens/pair.png) |
| **Загрузка и проверка** | **Готово к запуску** |
| ![Загрузка файлов](screens/downloading.png) | ![Установка завершена](screens/installed.png) |

Это кадры DeckDuo на ПК с тестовой картой. **1** — игры, **2** — приложения,
**3** — Wi-Fi, **4** — [магазин](https://github.com/sanekaleskandrov/Cardputer-Ports/blob/main/store/README.ru.md).
В магазине нажми **R**, выбери игру клавишами **W/S** и дважды нажми **Enter**.
На главном экране **W/S** листают игры, **Enter** запускает выбранную.
[Новые игры и кадры геймплея](https://sanekaleskandrov.github.io/ru/screenshots/#game-ffps).
В карточке игры **A/D** листают кадры, **Пробел** увеличивает выбранный кадр
[на весь экран](screens/gallery.png), **Backspace** возвращает назад.
**GET** — установка на microSD, **ON SD** — файл уже есть, **Local** —
локальная версия защищена от замены. При запуске и обновлении каталога
DeckDuo автоматически обновляет распознанные официальные сборки. Игры
из форков появляются с пометкой **Community**. В списке **A** выбирает GitHub
(по умолчанию). Недостающие файлы магазин ищет через [список источников GitHub](https://github.com/sanekaleskandrov/Cardputer-Ports/blob/main/store/GITHUB.ru.md).
**D** разрешает передачу через [DeckData](https://github.com/sanekaleskandrov/Cardputer-Ports/blob/main/store/README.ru.md) с ПК. Установленные приложения
открываются прямо из главного меню. Отдельный **BD-EN.bin** ниже — офлайн-библиотека.

## Как запустить

1. Скачай [BD-EN.bin](Firmware/BD-EN.bin) и, если хочешь проверить запуск,
   [HELLO.bin](Firmware/HELLO.bin). Скопируй их в `/Firmware` на карту SDHC
   или SDXC с FAT32. Оставь исходные имена файлов.
2. Безопасно извлеки карту. В старом совместимом RAM-лаунчере выбери
   **BD-EN.bin** и дважды нажми **Enter**. В DeckDuo 0.2 можно сразу запустить HELLO.
   Через встроенный загрузчик ESP32-S3 тот же файл можно запустить командой
   `python -m esptool --chip esp32s3 --port PORT --no-stub load-ram Firmware/BD-EN.bin`.
   Вместо `PORT` укажи последовательный порт платы.
3. **W/S** — перемещение по списку, **A/D** — на четыре строки, **Enter** —
   сведения о файле, ещё раз **Enter** — запуск. **Backspace** отменяет выбор,
   **R** обновляет список. В примере **HELLO.bin** клавиши **A/D** двигают блок.

`BD-EN.bin` работает в оперативной памяти. Он не заменяет загрузочный раздел
DeckDuo. При следующем включении плата запустится как обычно.

Лаунчер читает карту без записи. Он проверяет заголовки первых 100 файлов
`.bin` в `/Firmware`, пропускает себя и приложения для flash. Перед запуском
проверяет сегменты, точку входа, контрольную сумму и SHA-256. Эти проверки
выявляют повреждение файла, но не подтверждают авторство.

## Сборка и проверка

Понадобятся Python 3.10 или новее, `pip install esptool==5.7.0 pillow`,
исходники ESP-IDF **v5.5.2** и инструменты Espressif Xtensa **14.2.0_20241119**.
Укажи корень ESP-IDF в `IDF_PATH` и добавь `xtensa-esp32s3-elf-gcc` и `objcopy`
в `PATH`. Можно задать `CROSS_COMPILE` — полный путь с префиксом инструментов,
включая последний дефис. Для предпросмотра нужен компилятор C (`CC`, по умолчанию
`cc`). Сборка проверена в Windows.

```shell
python build.py --preview
python build.py --hello
python build.py
python check.py Firmware/HELLO.bin Firmware/BD-EN.bin
```

`--preview` проверяет переходы между экранами и заново создаёт скриншоты.
`build.py` размещает загрузчик выше области памяти приложений и упаковывает
его вместе с кодом переноса. Скрипт не открывает последовательный порт.
Оба образа прошли проверку на ПК. Запуск этой английской сборки на плате
пока не подтверждён.

## Для разработчиков

- [Первый RAM-порт](PORTING.ru.md) · [Инструкция на английском](PORTING.md)
- Навыки для агента: [портирование](.opencode/skills/bindeck-port/SKILL.md) · [публикация](.opencode/skills/bindeck-release/SKILL.md)
- [Коллекция портов](https://github.com/sanekaleskandrov/Cardputer-Ports/blob/main/README.ru.md) · [Форк reVC-ADV](https://github.com/sanekaleskandrov/reVC-ADV/tree/cardputer-adv/Cardputer)

Драйверы платы, чтение FAT и разбор образов взяты из проектов для Cardputer
ADV. Обработчики регистровых окон извлекаются при сборке из
[ESP-IDF](https://github.com/espressif/esp-idf/tree/v5.5.2/components/xtensa).
