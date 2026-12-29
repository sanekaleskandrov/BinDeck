# BinDeck · Cardputer ADV

[English](README.md) · **Русский**

BinDeck — англоязычный лаунчер для **M5Stack Cardputer ADV (K132-Adv)**.
Он читает приложения ESP32-S3 с microSD, проверяет выбранный файл и запускает
его в оперативной памяти. Для запуска не нужны Wi-Fi, компьютер или аккаунт.

| Библиотека | Подтверждение запуска |
|---|---|
| ![Список RAM-приложений](screens/library.png) | ![Проверка выбранного файла](screens/launch.png) |

Кадры получены на ПК с помощью того же построчного рендера, что и на устройстве.
Экран 240×135 увеличен втрое, имена файлов приведены для примера.
[Проверка образа](screens/verify.png) · [Пустая карта](screens/empty.png) ·
[Ошибка целостности](screens/error.png)

## DeckDuo · Магазин игр

| Главное меню | Библиотека с логотипами |
|---|---|
| ![Меню DeckDuo](screens/deckduo.png) | ![Библиотека DeckDuo](screens/deck-library.png) |
| **Каталог с GitHub** | **Установка Signal Grid** |
| ![Список игр](screens/store.png) | ![Карточка Signal Grid](screens/install.png) |
| **GTA San Andreas** | **Buckshot Roulette** |
| ![Установка SA-STATE](screens/san-andreas.png) | ![Установка BRM](screens/roulette.png) |
| **Загрузка и проверка** | **Готово к запуску** |
| ![Загрузка файлов](screens/downloading.png) | ![Установка завершена](screens/installed.png) |

Это кадры отдельной тестовой сборки DeckDuo на ПК с примером содержимого карты.
В главном меню **A/D** переключают раздел, **Enter** открывает его.
Нажми **3**, чтобы настроить Wi-Fi, и **4**, чтобы открыть [магазин игр](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store).
В карточке игры **A/D** листают кадры, **Пробел** увеличивает выбранный кадр
[на весь экран](screens/gallery.png), **Backspace** возвращает назад.
**GET** — установка на microSD, **ON SD** — файл уже есть, **Local** —
локальная версия защищена от замены. При запуске и обновлении каталога
DeckDuo автоматически обновляет распознанные официальные сборки. Игры
из форков появляются с пометкой **Community**. Для установки данных SA-STATE
и BRM запусти [DeckData](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store)
на ПК со своими архивами. Установленные приложения
открываются в BinDeck. Отдельный **BD-EN.bin** ниже — офлайн-библиотека.

## Как запустить

1. Скачай [BD-EN.bin](Firmware/BD-EN.bin) и, если хочешь проверить запуск,
   [HELLO.bin](Firmware/HELLO.bin). Скопируй их в `/Firmware` на карту SDHC
   или SDXC с FAT32. Оставь исходные имена файлов.
2. Безопасно извлеки карту. Если уже установлен DeckDuo, нажми **1**, выбери
   **BD-EN.bin** в старом меню BinDeck и дважды нажми **Enter**.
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
