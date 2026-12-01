# Protocol Atlas — справочник по сетевым протоколам

**Живая версия сайта:** https://liza-spec-a.github.io/protocol-atlas/

Небольшой учебный проект и база знаний по материалам сайта [Protocol Explorer](https://protocol-explorer-alpha.vercel.app/). Собрала и разложила по полочкам все 39 протоколов с оригинального ресурса: по темам, по уровням модели OSI и по тому, как они связаны между собой.

Сделала в двух форматах сразу — как обычный статический сайт (чтобы удобно листать, искать и смотреть схему связей) и как папку с Markdown-конспектами прямо в репозитории.

## Что есть на сайте

- **Каталог** — все 39 протоколов разбиты на 8 разделов. Можно фильтровать по уровню OSI, наличию шифрования или искать по названию, порту и RFC.
- **Стек OSI** — распределение протоколов по 7 уровням и наглядный разбор того, какие протоколы срабатывают по очереди при открытии обычной веб-страницы.
- **Карта связей** — интерактивная схема, на которой видно, какой протокол работает поверх какого, что отвечает за шифрование и какие есть альтернативы.
- **Сравнение** — несколько готовых разборов частых пар (например, TCP/UDP/QUIC, WireGuard/IPsec, DNS/DoH/DNSSEC, IMAP/POP3) и возможность сравнить любые 2–3 протокола вручную.
- **Обучение и глоссарий** — 4 порядка изучения тем (прогресс сохраняется в браузере) и короткий словарь базовых терминов вроде NAT, TTL, SNI и рукопожатий.

Внутри карточки каждого протокола есть описание, основные характеристики (порты, транспорт, RFC), пошаговый ход обмена пакетами и ссылки на связанные протоколы.

## Как устроен репозиторий

- `index.html` и `assets/` — сам сайт (чистый HTML, CSS и JS без сборки и фреймворков)
- `data/protocols.json` — все данные в одном JSON-файле
- `knowledge-base/` — текстовая база знаний в Markdown, разложенная по папкам
- `scripts/build_knowledge_base.py` — скрипт, который собирает Markdown-заметки и файл данных для сайта из `data/protocols.json`

## Разделы базы знаний

1. [Канальный уровень и доступ к сети](./knowledge-base/01-link-and-access/README.md) — Ethernet, Wi-Fi (WPA2), WPA3, RADIUS (802.1X), PPPoE, Captive Portal
2. [Сетевой уровень, маршрутизация и диагностика](./knowledge-base/02-network-and-routing/README.md) — IP, IPv6, BGP, ICMP, IGMP
3. [Транспортный уровень](./knowledge-base/03-transport/README.md) — TCP, UDP, QUIC
4. [Имена, автонастройка и синхронизация времени](./knowledge-base/04-infrastructure-and-naming/README.md) — DNS, DNS over HTTPS, DNSSEC, DHCP, NTP
5. [Веб-протоколы и проксирование](./knowledge-base/05-web-and-proxies/README.md) — HTTP, HTTPS, WebSocket, HTTP Proxy, SOCKS5, Reverse Proxy
6. [Коммуникации реального времени и медиа](./knowledge-base/06-realtime-and-media/README.md) — WebRTC, SIP, RTSP, RTMP
7. [Шифрование, удалённый доступ и VPN](./knowledge-base/07-security-and-vpn/README.md) — TLS/SSL, SSH, WireGuard, IPsec
8. [Почта, файлы и промышленные сети](./knowledge-base/08-mail-files-and-ot/README.md) — SMTP, POP3, IMAP, FTP, SMB, Modbus

Отдельные сводные файлы в базе знаний: [модель OSI](./knowledge-base/osi-model.md), [карта связей](./knowledge-base/relationships.md), [глоссарий](./knowledge-base/glossary.md) и [маршруты изучения](./knowledge-base/learning-paths.md).

## Как запустить локально

Можно просто открыть `index.html` в браузере, либо поднять локальный сервер в корне папки:

```bash
python3 -m http.server 8080
```

После этого сайт откроется на `http://localhost:8080/`.

---

Материалы основаны на курсе [Protocol Explorer](https://protocol-explorer-alpha.vercel.app/) (Dilum Sanjaya).
