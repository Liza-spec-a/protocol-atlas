# SMTP — Отправка почты

**Полное название:** Simple Mail Transfer Protocol  
**Тематический раздел:** [Электронная почта, файлы и промышленные сети](./README.md)  
**Уровень модели OSI:** Уровень 7 — Прикладной (`Application`)  
**Порты / идентификатор:** `TCP 587 / 465 / 25` · **Транспорт:** TCP (+ STARTTLS/TLS) · **Статус защиты:** Защита опциональна (TLS)  
**Спецификация:** `RFC 5321, 6409`

## Обзор

SMTP переносит почту: из вашего почтового приложения на сервер провайдера, а с этого сервера на сервер получателя. Это разговор короткими текстовыми командами, на каждую из которых приходит трёхзначный код ответа. Чтение почты — другая задача, её решают IMAP или POP3.

## Ключевые характеристики

| Параметр | Значение |
| :--- | :--- |
| **Уровень** | Прикладной (уровень 7) |
| **Порты** | 465/587 отправка, 25 пересылка |
| **Транспортный** | TCP, обычно с TLS |
| **Команды** | EHLO, MAIL, RCPT, DATA |
| **Ответы** | 2xx ок, 3xx продолжайте, 4/5xx ошибка |
| **Описан в** | RFC 5321, RFC 6409 |

## Участники обмена

`Клиент` → `Маршрутизатор` → `Интернет` → `DNS-резолвер` → `smtp.example.com` → `mx.example.org`

## Пошаговый разбор (6 шагов)

### Шаг 1. Защищённое подключение
*Порт 465, TLS с самого начала*

Alice нажимает «Отправить». Её почтовое приложение подключается к серверу отправки провайдера, smtp.example.com, на порт 465. На этом порту TLS начинается сразу, поэтому весь разговор SMTP, включая её пароль, зашифрован.

- **Сервер:** smtp.example.com:465
- **Безопасность:** TLS с самого начала
- **Затем:** SMTP внутри TLS

**Ключевые пакеты этапа:**

- `Клиент → smtp.example.com` · **SYN** (`TCP`, 66 B): 52900 → 465 [SYN] Seq=0
- `smtp.example.com → Клиент` · **SYN-ACK** (`TCP`, 66 B): 465 → 52900 [SYN, ACK] Seq=0 Ack=1
- `Клиент → smtp.example.com` · **ACK** (`TCP`, 60 B): 52900 → 465 [ACK] Seq=1 Ack=1
- `Клиент → smtp.example.com` · **CLIENT HELLO** (`TLSv1.3`, 571 B): Client Hello (SNI=smtp.example.com)
- `smtp.example.com → Клиент` · **SERVER HELLO** (`TLSv1.3`, 2.9 KB): Server Hello + зашифрованное рукопожатие, 2 сегмента
- `Клиент → smtp.example.com` · **FINISHED** (`TLSv1.3`, 118 B): Change Cipher Spec, Finished (зашифровано)

### Шаг 2. Приветствие и вход
*EHLO, затем AUTH*

Сервер приветствует кодом 220. Приложение говорит EHLO, а сервер перечисляет, что поддерживает, включая AUTH. Приложение входит через AUTH PLAIN (имя пользователя и пароль в base64) и получает 235: вход выполнен.

- **Приветствие:** 220 … ESMTP
- **Возможности:** AUTH, PIPELINING, SIZE …
- **Результат входа:** 235 2.7.0

**Ключевые пакеты этапа:**

- `smtp.example.com → Клиент` · **220** (`SMTP (TLS)`, 112 B): 220 smtp.example.com ESMTP Postfix
- `Клиент → smtp.example.com` · **EHLO** (`SMTP (TLS)`, 95 B): EHLO alice-laptop
- `smtp.example.com → Клиент` · **250** (`SMTP (TLS)`, 208 B): 250 возможности (PIPELINING, SIZE, AUTH …)
- `Клиент → smtp.example.com` · **AUTH** (`SMTP (TLS)`, 109 B): AUTH PLAIN (учётные данные)
- `smtp.example.com → Клиент` · **235** (`SMTP (TLS)`, 113 B): 235 2.7.0 Authentication successful

### Шаг 3. Отправка письма
*Конверт, затем содержимое*

MAIL FROM и RCPT TO — это конверт: отправитель и получатель. PIPELINING позволяет уместить все три команды в одном пакете. После 354 идёт само письмо, которое заканчивается строкой из одной точки.

- **Конверт:** alice@ → bob@example.org
- **Конец содержимого:** Строка из одной «.»
- **Результат:** 250 Ok: queued

**Ключевые пакеты этапа:**

- `Клиент → smtp.example.com` · **MAIL · RCPT · DATA** (`SMTP (TLS)`, 140 B): MAIL FROM, RCPT TO, DATA (конвейером)
- `smtp.example.com → Клиент` · **250 · 250 · 354** (`SMTP (TLS)`, 141 B): 250 Ok, 250 Ok, 354 End data with <CR><LF>.<CR><LF>
- `Клиент → smtp.example.com` · **ПИСЬМО** (`SMTP (TLS)`, 395 B): Письмо (316 байт), затем «.»
- `smtp.example.com → Клиент` · **250 В ОЧЕРЕДИ** (`SMTP (TLS)`, 112 B): 250 2.0.0 Ok: queued as 4A1F2C3D9E

### Шаг 4. Поиск сервера Bob
*Запрос MX в DNS*

Теперь провайдер Alice должен доставить письмо в example.org. Он запрашивает в DNS запись MX этого домена, где указан сервер, принимающий его почту, а затем ищет адрес этого сервера.

- **Запись MX:** 10 mx.example.org
- **Адрес:** A 198.51.100.25
- **Спрашивает:** Провайдер Alice

**Ключевые пакеты этапа:**

- `smtp.example.com → DNS-резолвер` · **DNS-ЗАПРОС** (`DNS`, 82 B): Standard query MX example.org
- `DNS-резолвер → smtp.example.com` · **DNS-ОТВЕТ** (`DNS`, 101 B): Standard query response MX 10 mx.example.org
- `smtp.example.com → DNS-резолвер` · **DNS-ЗАПРОС** (`DNS`, 85 B): Standard query A mx.example.org
- `DNS-резолвер → smtp.example.com` · **DNS-ОТВЕТ** (`DNS`, 101 B): Standard query response A 198.51.100.25

### Шаг 5. Сервер — серверу
*Порт 25, переход на TLS через STARTTLS*

Провайдер подключается к mx.example.org на порт 25. Этот разговор начинается открытым текстом: приветствие и ответ на EHLO объявляют STARTTLS, провайдер запрашивает его, получает 220, и обе стороны переходят на TLS.

- **Сервер:** mx.example.org:25
- **Начинается как:** Открытый текст
- **Переход на TLS:** STARTTLS → 220 → TLS

**Ключевые пакеты этапа:**

- `smtp.example.com → mx.example.org` · **SYN** (`TCP`, 74 B): 41522 → 25 [SYN] Seq=0
- `mx.example.org → smtp.example.com` · **SYN-ACK** (`TCP`, 74 B): 25 → 41522 [SYN, ACK] Seq=0 Ack=1
- `smtp.example.com → mx.example.org` · **ACK** (`TCP`, 66 B): 41522 → 25 [ACK] Seq=1 Ack=1
- `mx.example.org → smtp.example.com` · **220** (`SMTP`, 100 B): 220 mx.example.org ESMTP Postfix
- `smtp.example.com → mx.example.org` · **EHLO** (`SMTP`, 89 B): EHLO smtp.example.com
- `mx.example.org → smtp.example.com` · **250** (`SMTP`, 188 B): 250 возможности (PIPELINING, STARTTLS …)
- `smtp.example.com → mx.example.org` · **STARTTLS** (`SMTP`, 76 B): STARTTLS
- `mx.example.org → smtp.example.com` · **220** (`SMTP`, 96 B): 220 2.0.0 Ready to start TLS
- `smtp.example.com → mx.example.org` · **CLIENT HELLO** (`TLSv1.3`, 583 B): Client Hello (SNI=mx.example.org)
- `mx.example.org → smtp.example.com` · **SERVER HELLO** (`TLSv1.3`, 2.9 KB): Server Hello + зашифрованное рукопожатие, 2 сегмента
- `smtp.example.com → mx.example.org` · **FINISHED** (`TLSv1.3`, 130 B): Change Cipher Spec, Finished (зашифровано)

### Шаг 6. Доставка
*Та же транзакция ещё раз*

Уже с TLS провайдер повторяет EHLO, затем конверт и письмо, теперь с добавленной подписью DKIM и заголовком Received. Сервер Bob проверяет SPF, DKIM и DMARC и принимает его.

- **Нужен вход:** Нет (сервер — серверу)
- **Сообщение:** 1316 байт (подписано)
- **Результат:** 250 Ok: queued

**Ключевые пакеты этапа:**

- `smtp.example.com → mx.example.org` · **EHLO** (`SMTP (TLS)`, 111 B): EHLO smtp.example.com
- `mx.example.org → smtp.example.com` · **250** (`SMTP (TLS)`, 196 B): 250 возможности (PIPELINING, SIZE …)
- `smtp.example.com → mx.example.org` · **MAIL · RCPT · DATA** (`SMTP (TLS)`, 162 B): MAIL FROM (SIZE=1316), RCPT TO, DATA
- `mx.example.org → smtp.example.com` · **250 · 250 · 354** (`SMTP (TLS)`, 153 B): 250 Ok, 250 Ok, 354 End data with <CR><LF>.<CR><LF>
- `smtp.example.com → mx.example.org` · **ПИСЬМО** (`SMTP (TLS)`, 1407 B): Письмо (1316 байт), затем «.»
- `mx.example.org → smtp.example.com` · **250 В ОЧЕРЕДИ** (`SMTP (TLS)`, 124 B): 250 2.0.0 Ok: queued as 7B3E9F01A2

## Взаимосвязи с другими протоколами

### На что опирается и с чем связан

- **Работает поверх** → [TCP](../03-transport/tcp.md): Отправляет и пересылает письма между серверами по TCP (порты 587, 465, 25)
- **Использует в работе** → [DNS](../04-infrastructure-and-naming/dns.md): Ищет MX-запись домена получателя, чтобы узнать адрес его почтового сервера
- **Эволюция / альтернатива** → [IMAP](../08-mail-files-and-ot/imap.md): SMTP отправляет исходящую почту, IMAP читает и синхронизирует входящую

### Какие протоколы используют или дополняют его

- [TLS/SSL](../07-security-and-vpn/tls.md) (**Защищает / шифрует**): Защищает отправку и межоператорскую доставку почты (STARTTLS / SMTPS)

[← К разделу «Электронная почта, файлы и промышленные сети»](./README.md) · [Карта базы знаний](../README.md)
