# Маршруты изучения сетевых протоколов

Четыре логических маршрута для последовательного освоения всех 39 протоколов.

## 1. Путь одного клика: как открывается сайт
*Базовый маршрут · От подключения к Wi-Fi до отрисовки защищённой страницы по HTTP/3*

1. [Ethernet](./01-link-and-access/ethernet.md) — Кадры и коммутаторы (L2, `— (L2 MAC)`)
2. [Wi-Fi](./01-link-and-access/wifi.md) — Подключение к сети (L2, `— (L2 802.11)`)
3. [DHCP](./04-infrastructure-and-naming/dhcp.md) — Получение адреса (L7, `UDP 67 / 68`)
4. [IP](./02-network-and-routing/ip.md) — Адресация и маршрутизация (L3, `— (L3)`)
5. [DNS](./04-infrastructure-and-naming/dns.md) — Разрешение имён (L7, `UDP/TCP 53`)
6. [TCP](./03-transport/tcp.md) — Надёжная доставка (L4, `Порты 1–65535`)
7. [TLS/SSL](./07-security-and-vpn/tls.md) — Шифрование (L6, `Порт приложения`)
8. [HTTP](./05-web-and-proxies/http.md) — Общение в вебе (L7, `TCP 80`)
9. [HTTPS](./05-web-and-proxies/https.md) — Защищённый веб (L7, `TCP 443`)
10. [QUIC](./03-transport/quic.md) — HTTP/3 поверх UDP (L4, `UDP 443`)

## 2. Безопасность, шифрование и приватность
*Фокус на защиту · Как интернет доказывает подлинность, скрывает запросы и строит зашифрованные туннели*

1. [TLS/SSL](./07-security-and-vpn/tls.md) — Шифрование (L6, `Порт приложения`)
2. [HTTPS](./05-web-and-proxies/https.md) — Защищённый веб (L7, `TCP 443`)
3. [DNS over HTTPS](./04-infrastructure-and-naming/doh.md) — Приватно (L7, `TCP 443`)
4. [DNSSEC](./04-infrastructure-and-naming/dnssec.md) — Подписанные ответы (L7, `UDP/TCP 53`)
5. [WPA3](./01-link-and-access/wpa3.md) — Более безопасный Wi-Fi (L2, `— (L2 802.11)`)
6. [RADIUS](./01-link-and-access/radius.md) — Вход в Wi-Fi (L2, `UDP 1812`)
7. [SSH](./07-security-and-vpn/ssh.md) — Безопасный удалённый вход (L7, `TCP 22`)
8. [WireGuard](./07-security-and-vpn/wireguard.md) — Современный VPN (L3, `UDP 51820`)
9. [IPsec](./07-security-and-vpn/ipsec.md) — IKEv2 и ESP (L3, `UDP 500/4500, ESP 50`)

## 3. Анатомия сетей и инфраструктуры
*Сетевой инженер · Как маршрутизируется интернет, настраивается IPv6, работают ping, IPTV и точное время*

1. [Ethernet](./01-link-and-access/ethernet.md) — Кадры и коммутаторы (L2, `— (L2 MAC)`)
2. [PPPoE](./01-link-and-access/pppoe.md) — Вход в широкополосную сеть (L2, `— (EtherType 0x8863)`)
3. [IP](./02-network-and-routing/ip.md) — Адресация и маршрутизация (L3, `— (L3)`)
4. [IPv6](./02-network-and-routing/ipv6.md) — Настройка адреса (L3, `— (L3)`)
5. [ICMP](./02-network-and-routing/icmp.md) — Диагностика сети (L3, `— (IP proto 1)`)
6. [BGP](./02-network-and-routing/bgp.md) — Маршруты интернета (L7, `TCP 179`)
7. [IGMP](./02-network-and-routing/igmp.md) — Мультикаст-ТВ (L3, `— (IP proto 2)`)
8. [NTP](./04-infrastructure-and-naming/ntp.md) — Установка часов (L7, `UDP 123`)
9. [Captive Portal](./01-link-and-access/portal.md) — Вход (L7, `TCP 80 / 443`)

## 4. Сервисы, медиа, прокси и промышленность
*Прикладные системы · Звонки, стриминг, почта, корпоративные файлы, прокси-архитектура и ПЛК*

1. [WebSocket](./05-web-and-proxies/websocket.md) — Обновления в реальном времени (L7, `TCP 80 / 443`)
2. [WebRTC](./06-realtime-and-media/webrtc.md) — Видеозвонок (L7, `Динамический UDP`)
3. [SIP](./06-realtime-and-media/sip.md) — Звонки через интернет (L7, `UDP/TCP 5060`)
4. [RTSP](./06-realtime-and-media/rtsp.md) — Потоки с IP-камер (L7, `TCP 554`)
5. [RTMP](./06-realtime-and-media/rtmp.md) — Загрузка трансляций (L7, `TCP 1935`)
6. [HTTP Proxy](./05-web-and-proxies/proxy.md) — Через прокси (L7, `TCP 8080 / 3128`)
7. [SOCKS5](./05-web-and-proxies/socks.md) — Любое соединение (L5, `TCP 1080`)
8. [Reverse Proxy](./05-web-and-proxies/reverse.md) — Разгрузка (L7, `TCP 443 → бэкенд`)
9. [SMTP](./08-mail-files-and-ot/smtp.md) — Отправка почты (L7, `TCP 587 / 465 / 25`)
10. [IMAP](./08-mail-files-and-ot/imap.md) — Почта в синхронизации (L7, `TCP 993 / 143`)
11. [POP3](./08-mail-files-and-ot/pop3.md) — Загрузка почты (L7, `TCP 995 / 110`)
12. [FTP](./08-mail-files-and-ot/ftp.md) — Передача файлов (L7, `TCP 21 + данные`)
13. [SMB](./08-mail-files-and-ot/smb.md) — Общие папки (L7, `TCP 445`)
14. [Modbus](./08-mail-files-and-ot/modbus.md) — Разговор с ПЛК (L7, `TCP 502`)

