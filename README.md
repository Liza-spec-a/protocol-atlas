# Атлас сетевых протоколов (Protocol Atlas)

> **Открыть интерактивный сайт (GitHub Pages):** https://liza-spec-a.github.io/protocol-atlas/

Систематизированная база знаний и интерактивный веб-сайт, созданный на основе материалов курса **[Protocol Explorer](https://protocol-explorer-alpha.vercel.app/)**.

Проект объединяет **39 сетевых протоколов**, **231 пошаговый разбор**, **520 декодированных пакетов**, **16 ключевых сетевых концепций** и **82 направленные семантические связи** в единую понятную, структурированную систему — доступную одновременно в виде **интерактивного веб-атласа** и **базы знаний из взаимосвязанных Markdown-заметок**.

---

## Возможности интерактивного сайта (`index.html`)

- **Каталог по 8 тематическим доменам** — фильтрация по темам, уровням модели OSI (`L2–L7`), уровню безопасности и мгновенный поиск по названиям, портам и RFC.
- **Интерактивный стек OSI** — наглядная раскладка всех 39 протоколов по 7 уровням модели OSI + сквозной разбор *«Путь одного клика: как открывается `https://www.example.com`»*.
- **Карта взаимосвязей (SVG-граф знаний)** — архитектурная схема 39 протоколов и 82 связей четырёх типов (*работает поверх*, *защищает*, *использует*, *альтернатива / эволюция*) с интерактивным инспектором зависимостей.
- **Лаборатория сравнений** — 7 готовых аналитических разборов (*TCP vs UDP vs QUIC*, *WireGuard vs IPsec*, *DNS vs DoH vs DNSSEC*, *HTTP Proxy vs SOCKS5 vs Reverse Proxy*, *SMTP vs POP3 vs IMAP*, *Wi-Fi vs WPA3 vs RADIUS*, *WebRTC vs SIP vs RTSP vs RTMP*) и конструктор сравнения любых 2–3 протоколов.
- **Маршруты изучения и глоссарий** — 4 последовательных трека освоения с сохранением прогресса в браузере и словарь 16 сквозных понятий.
- **Детальные карточки протоколов** — пошаговый разбор каждого этапа обмена с трассировкой пакетов, участниками сети, техническими характеристиками и кликабельными переходами по связям.
- **Светлая и тёмная темы**, быстрый поиск `⌘K` / `/`, нулевые внешние зависимости для запуска (работает как на GitHub Pages, так и при прямом открытии `index.html`).

---

## Структура проекта

```text
protocol-atlas/
├── index.html                           # Интерактивный веб-атлас (готов к GitHub Pages)
├── assets/
│   ├── styles.css                       # Адаптивный дизайн (светлая и тёмная темы)
│   ├── app.js                           # Логика каталога, стека OSI, SVG-графа, компаратора и поиска
│   └── data.js                          # Датасет для мгновенной работы сайта без сборки
├── data/
│   └── protocols.json                   # Нормализованная база данных в формате JSON
├── scripts/
│   └── build_knowledge_base.py          # Скрипт сборки датасета и Markdown-базы знаний
└── knowledge-base/                      # Структурированная база знаний (52 Markdown-файла)
    ├── README.md                        # Главная карта базы знаний
    ├── osi-model.md                     # Распределение 39 протоколов по 7 уровням OSI
    ├── relationships.md                 # Mermaid-диаграмма и полный реестр 82 связей
    ├── glossary.md                      # Словарь 16 сквозных понятий со ссылками
    ├── learning-paths.md                # 4 маршрута изучения
    ├── 01-link-and-access/              # Ethernet, Wi-Fi, WPA3, RADIUS, PPPoE, Captive Portal
    ├── 02-network-and-routing/          # IP, IPv6, BGP, ICMP, IGMP
    ├── 03-transport/                    # TCP, UDP, QUIC
    ├── 04-infrastructure-and-naming/    # DNS, DNS over HTTPS, DNSSEC, DHCP, NTP
    ├── 05-web-and-proxies/              # HTTP, HTTPS, WebSocket, HTTP Proxy, SOCKS5, Reverse Proxy
    ├── 06-realtime-and-media/           # WebRTC, SIP, RTSP, RTMP
    ├── 07-security-and-vpn/             # TLS/SSL, SSH, WireGuard, IPsec
    └── 08-mail-files-and-ot/            # SMTP, POP3, IMAP, FTP, SMB, Modbus
```

---

## Тематическая таксономия (8 доменов · 39 протоколов)

| № | Раздел | Протоколы |
| :-: | :--- | :--- |
| 01 | [Канальный уровень и доступ к сети](./knowledge-base/01-link-and-access/README.md) | Ethernet, Wi-Fi (WPA2), WPA3, RADIUS (802.1X), PPPoE, Captive Portal |
| 02 | [Сетевой уровень, маршрутизация и диагностика](./knowledge-base/02-network-and-routing/README.md) | IP, IPv6, BGP, ICMP, IGMP |
| 03 | [Транспортный уровень](./knowledge-base/03-transport/README.md) | TCP, UDP, QUIC |
| 04 | [Имена, автонастройка и синхронизация времени](./knowledge-base/04-infrastructure-and-naming/README.md) | DNS, DNS over HTTPS, DNSSEC, DHCP, NTP |
| 05 | [Веб-протоколы и проксирование](./knowledge-base/05-web-and-proxies/README.md) | HTTP, HTTPS, WebSocket, HTTP Proxy, SOCKS5, Reverse Proxy |
| 06 | [Коммуникации реального времени и медиа](./knowledge-base/06-realtime-and-media/README.md) | WebRTC, SIP, RTSP, RTMP |
| 07 | [Шифрование, удалённый доступ и VPN](./knowledge-base/07-security-and-vpn/README.md) | TLS/SSL, SSH, WireGuard, IPsec |
| 08 | [Электронная почта, файлы и промышленные сети](./knowledge-base/08-mail-files-and-ot/README.md) | SMTP, POP3, IMAP, FTP, SMB, Modbus |

---

## Локальный запуск

Сайт не требует сборки или установки пакетов — достаточно открыть `index.html` в браузере или запустить встроенный локальный сервер:

```bash
python3 -m http.server 8080
```

После этого откройте `http://localhost:8080/` в браузере.

## Источник материалов

Все технические описания, пошаговые разборы и структура пакетов систематизированы по материалам образовательного проекта [Protocol Explorer](https://protocol-explorer-alpha.vercel.app/) (автор — Dilum Sanjaya).
