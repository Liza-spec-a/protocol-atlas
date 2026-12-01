# Взаимосвязи сетевых протоколов

Протоколы в интернете не существуют изолированно: прикладные сервисы опираются на транспорт, транспорт — на IP, IP — на канальный уровень, а протоколы безопасности и прокси встраиваются между слоями.

## Ключевая архитектура веб-стека и туннелей

```mermaid
flowchart BT
  eth["Ethernet (L2)"]
  wifi["Wi-Fi WPA2 (L2)"]
  wpa3["WPA3 SAE"] -.->|усиливает| wifi
  rad["RADIUS 802.1X"] -.->|Enterprise| wifi
  pppoe["PPPoE (L2)"] --> eth
  ip["IPv4 (L3)"] --> eth
  ip --> wifi
  ip --> pppoe
  ipv6["IPv6 (L3)"] --> eth
  wg["WireGuard VPN"] --> udp["UDP (L4)"]
  ipsec["IPsec IKEv2/ESP"] -.->|шифрует| ip
  tcp["TCP (L4)"] --> ip
  udp --> ip
  quic["QUIC / HTTP3 (L4)"] --> udp
  tls["TLS/SSL (L6)"] --> tcp
  http["HTTP (L7)"] --> tcp
  https["HTTPS (L7)"] --> tls
  ws["WebSocket"] --> http
  dns["DNS (L7)"] --> udp
  doh["DNS over HTTPS"] --> https
  dnssec["DNSSEC"] -.->|подписывает| dns
```

## Полный реестр связей

| От протокола | Тип связи | К протоколу | Пояснение |
| :--- | :--- | :--- | :--- |
| [PPPoE](./01-link-and-access/pppoe.md) | Работает поверх | [Ethernet](./01-link-and-access/ethernet.md) | Инкапсулирует PPP-сеансы внутри кадров Ethernet |
| [WPA3](./01-link-and-access/wpa3.md) | Защищает / шифрует | [Wi-Fi](./01-link-and-access/wifi.md) | Заменяет рукопожатие WPA2 на устойчивый к перебору SAE |
| [RADIUS](./01-link-and-access/radius.md) | Защищает / шифрует | [Wi-Fi](./01-link-and-access/wifi.md) | Обеспечивает индивидуальный вход пользователей (802.1X Enterprise) |
| [IP](./02-network-and-routing/ip.md) | Работает поверх | [Ethernet](./01-link-and-access/ethernet.md) | Передаётся внутри кадров Ethernet в проводных локальных сетях |
| [IP](./02-network-and-routing/ip.md) | Работает поверх | [Wi-Fi](./01-link-and-access/wifi.md) | Передаётся внутри кадров 802.11 в беспроводных сетях |
| [IP](./02-network-and-routing/ip.md) | Работает поверх | [PPPoE](./01-link-and-access/pppoe.md) | Доставляется через PPPoE-сеанс от домашнего маршрутизатора к провайдеру |
| [IPv6](./02-network-and-routing/ipv6.md) | Работает поверх | [Ethernet](./01-link-and-access/ethernet.md) | Переносится кадрами Ethernet с поиском соседей вместо ARP |
| [IPv6](./02-network-and-routing/ipv6.md) | Работает поверх | [Wi-Fi](./01-link-and-access/wifi.md) | Настраивает адрес самостоятельно по SLAAC в беспроводных сетях |
| [IPv6](./02-network-and-routing/ipv6.md) | Эволюция / альтернатива | [IP](./02-network-and-routing/ip.md) | 128-битный преемник IPv4, устраняющий дефицит адресов и нужду в NAT |
| [ICMP](./02-network-and-routing/icmp.md) | Работает поверх | [IP](./02-network-and-routing/ip.md) | Вложен напрямую в IP-пакеты (протокол 1) для диагностики и ошибок |
| [IPv6](./02-network-and-routing/ipv6.md) | Использует в работе | [ICMP](./02-network-and-routing/icmp.md) | Использует ICMPv6 (Neighbor Discovery и Router Advertisement) для автонастройки |
| [IGMP](./02-network-and-routing/igmp.md) | Работает поверх | [IP](./02-network-and-routing/ip.md) | Вложен в IP (протокол 2) для управления подписками на мультикаст |
| [IGMP](./02-network-and-routing/igmp.md) | Использует в работе | [Ethernet](./01-link-and-access/ethernet.md) | Коммутаторы отслеживают IGMP-отчёты, чтобы слать ТВ-поток только нужным портам |
| [Ethernet](./01-link-and-access/ethernet.md) | Эволюция / альтернатива | [Wi-Fi](./01-link-and-access/wifi.md) | Проводная коммутация 802.3 против беспроводной среды 802.11 |
| [TCP](./03-transport/tcp.md) | Работает поверх | [IP](./02-network-and-routing/ip.md) | Превращает IP-пакеты в надёжный упорядоченный поток байтов |
| [UDP](./03-transport/udp.md) | Работает поверх | [IP](./02-network-and-routing/ip.md) | Отправляет лёгкие независимые датаграммы поверх IP без повторов |
| [QUIC](./03-transport/quic.md) | Работает поверх | [UDP](./03-transport/udp.md) | Реализует надёжные независимые потоки и TLS 1.3 поверх UDP |
| [QUIC](./03-transport/quic.md) | Эволюция / альтернатива | [TCP](./03-transport/tcp.md) | Устраняет блокировку начала очереди (HoL) и ускоряет рукопожатие до 1 RTT |
| [TCP](./03-transport/tcp.md) | Эволюция / альтернатива | [UDP](./03-transport/udp.md) | Гарантированная доставка и порядок против минимальной задержки |
| [BGP](./02-network-and-routing/bgp.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Устанавливает долгие сеансы обмена таблицами маршрутов по TCP 179 |
| [BGP](./02-network-and-routing/bgp.md) | Использует в работе | [IP](./02-network-and-routing/ip.md) | Объявляет префиксы IP-сетей между автономными системами интернета |
| [DNS](./04-infrastructure-and-naming/dns.md) | Работает поверх | [UDP](./03-transport/udp.md) | Короткие запросы и ответы идут по UDP 53 (TCP при больших ответах) |
| [DNS over HTTPS](./04-infrastructure-and-naming/doh.md) | Работает поверх | [HTTPS](./05-web-and-proxies/https.md) | Отправляет стандартные DNS-сообщения внутри зашифрованного HTTPS-соединения |
| [DNS over HTTPS](./04-infrastructure-and-naming/doh.md) | Защищает / шифрует | [DNS](./04-infrastructure-and-naming/dns.md) | Скрывает запрашиваемые доменные имена от локальной сети и провайдера |
| [DNSSEC](./04-infrastructure-and-naming/dnssec.md) | Защищает / шифрует | [DNS](./04-infrastructure-and-naming/dns.md) | Подписывает DNS-записи цепочкой доверия от корня для защиты от подделки |
| [DNS over HTTPS](./04-infrastructure-and-naming/doh.md) | Эволюция / альтернатива | [DNSSEC](./04-infrastructure-and-naming/dnssec.md) | DoH шифрует канал от подслушивания, DNSSEC доказывает подлинность ответа |
| [DHCP](./04-infrastructure-and-naming/dhcp.md) | Работает поверх | [UDP](./03-transport/udp.md) | Использует широковещательные UDP-пакеты (порты 67 и 68) для выдачи адреса |
| [DHCP](./04-infrastructure-and-naming/dhcp.md) | Использует в работе | [Ethernet](./01-link-and-access/ethernet.md) | Выдаёт IP-настройки по MAC-адресу нового устройства в локальной сети |
| [IPv6](./02-network-and-routing/ipv6.md) | Эволюция / альтернатива | [DHCP](./04-infrastructure-and-naming/dhcp.md) | SLAAC в IPv6 позволяет получить адрес без DHCP-сервера |
| [NTP](./04-infrastructure-and-naming/ntp.md) | Работает поверх | [UDP](./03-transport/udp.md) | Обменивается 48-байтными временными метками по UDP 123 |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Добавляет шифрование и проверку сертификата поверх TCP-соединения |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Использует в работе | [NTP](./04-infrastructure-and-naming/ntp.md) | Проверка срока действия сертификатов требует точных системных часов |
| [SSH](./07-security-and-vpn/ssh.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Создаёт зашифрованный канал удалённого доступа по TCP 22 |
| [WireGuard](./07-security-and-vpn/wireguard.md) | Работает поверх | [UDP](./03-transport/udp.md) | Переносит зашифрованные IP-пакеты в компактном VPN-туннеле по UDP 51820 |
| [WireGuard](./07-security-and-vpn/wireguard.md) | Защищает / шифрует | [IP](./02-network-and-routing/ip.md) | Шифрует весь исходящий IP-трафик устройства через VPN-сервер |
| [IPsec](./07-security-and-vpn/ipsec.md) | Защищает / шифрует | [IP](./02-network-and-routing/ip.md) | Защищает IP-пакеты с помощью согласования IKEv2 и шифрования ESP |
| [IPsec](./07-security-and-vpn/ipsec.md) | Использует в работе | [UDP](./03-transport/udp.md) | Использует UDP 500 и 4500 для рукопожатия IKEv2 и обхода NAT |
| [WireGuard](./07-security-and-vpn/wireguard.md) | Эволюция / альтернатива | [IPsec](./07-security-and-vpn/ipsec.md) | Минималистичная криптография и 1 RTT против гибкого корпоративного стандарта IKEv2 |
| [WPA3](./01-link-and-access/wpa3.md) | Эволюция / альтернатива | [RADIUS](./01-link-and-access/radius.md) | Домашний WPA3-Personal с общим паролем против корпоративного 802.1X Enterprise |
| [HTTP](./05-web-and-proxies/http.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Передаёт текстовые запросы и ответы веб-страниц по TCP 80 |
| [HTTP](./05-web-and-proxies/http.md) | Использует в работе | [DNS](./04-infrastructure-and-naming/dns.md) | Узнаёт IP-адрес сайта по доменному имени перед открытием соединения |
| [HTTPS](./05-web-and-proxies/https.md) | Работает поверх | [TLS/SSL](./07-security-and-vpn/tls.md) | Оборачивает HTTP-трафик в защищённый канал TLS 1.3 |
| [HTTPS](./05-web-and-proxies/https.md) | Защищает / шифрует | [HTTP](./05-web-and-proxies/http.md) | Защищает веб-обмен от подслушивания и подмены в сети |
| [HTTPS](./05-web-and-proxies/https.md) | Использует в работе | [DNS](./04-infrastructure-and-naming/dns.md) | Разрешает имя хоста до установки TCP и TLS-соединения |
| [QUIC](./03-transport/quic.md) | Эволюция / альтернатива | [HTTPS](./05-web-and-proxies/https.md) | HTTP/3 поверх QUIC — современная замена связки HTTP/2 + TLS + TCP |
| [WebSocket](./05-web-and-proxies/websocket.md) | Работает поверх | [HTTP](./05-web-and-proxies/http.md) | Начинается с HTTP-запроса Upgrade и переключается на двусторонние кадры |
| [WebSocket](./05-web-and-proxies/websocket.md) | Использует в работе | [TLS/SSL](./07-security-and-vpn/tls.md) | Защищённый вариант wss:// работает поверх TLS на порту 443 |
| [Captive Portal](./01-link-and-access/portal.md) | Работает поверх | [HTTP](./05-web-and-proxies/http.md) | Перехватывает открытый HTTP-запрос ОС и перенаправляет на страницу входа |
| [Captive Portal](./01-link-and-access/portal.md) | Использует в работе | [DHCP](./04-infrastructure-and-naming/dhcp.md) | Опция DHCP 114 позволяет сети заранее сообщить URL страницы входа |
| [HTTP Proxy](./05-web-and-proxies/proxy.md) | Работает поверх | [HTTP](./05-web-and-proxies/http.md) | Получает веб-страницы от имени клиента и создаёт туннель методом CONNECT |
| [HTTP Proxy](./05-web-and-proxies/proxy.md) | Использует в работе | [TLS/SSL](./07-security-and-vpn/tls.md) | Для HTTPS-сайтов пробрасывает зашифрованный TLS-поток вслепую через CONNECT |
| [SOCKS5](./05-web-and-proxies/socks.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Ретранслирует любые TCP и UDP-соединения на сеансовом уровне (порт 1080) |
| [SOCKS5](./05-web-and-proxies/socks.md) | Использует в работе | [SSH](./07-security-and-vpn/ssh.md) | Команда ssh -D мгновенно поднимает локальный SOCKS5-прокси через SSH-туннель |
| [Reverse Proxy](./05-web-and-proxies/reverse.md) | Работает поверх | [HTTPS](./05-web-and-proxies/https.md) | Принимает внешние HTTPS-подключения и завершает TLS перед серверами приложений |
| [Reverse Proxy](./05-web-and-proxies/reverse.md) | Использует в работе | [HTTP](./05-web-and-proxies/http.md) | Передаёт расшифрованные запросы во внутреннюю сеть с заголовками X-Forwarded-* |
| [HTTP Proxy](./05-web-and-proxies/proxy.md) | Эволюция / альтернатива | [Reverse Proxy](./05-web-and-proxies/reverse.md) | Прямой прокси действует от лица клиента, обратный — защищает и балансирует серверы |
| [HTTP Proxy](./05-web-and-proxies/proxy.md) | Эволюция / альтернатива | [SOCKS5](./05-web-and-proxies/socks.md) | HTTP-прокси понимает веб-запросы, SOCKS5 пересылает байты любого протокола |
| [WebRTC](./06-realtime-and-media/webrtc.md) | Работает поверх | [UDP](./03-transport/udp.md) | Передаёт медиапотоки (SRTP) напрямую между браузерами по UDP |
| [WebRTC](./06-realtime-and-media/webrtc.md) | Использует в работе | [TLS/SSL](./07-security-and-vpn/tls.md) | Использует DTLS (версию TLS для UDP) для обязательного шифрования звонка |
| [SIP](./06-realtime-and-media/sip.md) | Работает поверх | [UDP](./03-transport/udp.md) | Устанавливает голосовые вызовы сигналами INVITE/200/ACK, голос идёт по RTP/UDP |
| [WebRTC](./06-realtime-and-media/webrtc.md) | Эволюция / альтернатива | [SIP](./06-realtime-and-media/sip.md) | Браузерный P2P-стек с пробиванием NAT против классической IP-телефонии |
| [RTSP](./06-realtime-and-media/rtsp.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Управляет потоком IP-камеры командами SETUP/PLAY/TEARDOWN по TCP 554 |
| [RTSP](./06-realtime-and-media/rtsp.md) | Использует в работе | [UDP](./03-transport/udp.md) | Видео H.264 с камеры часто доставляется по RTP поверх UDP |
| [RTMP](./06-realtime-and-media/rtmp.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Загружает живой видеопоток H.264/AAC со стримерского ПО на платформу по TCP 1935 |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Защищает / шифрует | [RTMP](./06-realtime-and-media/rtmp.md) | RTMPS оборачивает загрузку трансляции в TLS |
| [RTSP](./06-realtime-and-media/rtsp.md) | Эволюция / альтернатива | [RTMP](./06-realtime-and-media/rtmp.md) | Запрос живого потока с камер (pull) против отправки стрима на платформу (push) |
| [SMTP](./08-mail-files-and-ot/smtp.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Отправляет и пересылает письма между серверами по TCP (порты 587, 465, 25) |
| [SMTP](./08-mail-files-and-ot/smtp.md) | Использует в работе | [DNS](./04-infrastructure-and-naming/dns.md) | Ищет MX-запись домена получателя, чтобы узнать адрес его почтового сервера |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Защищает / шифрует | [SMTP](./08-mail-files-and-ot/smtp.md) | Защищает отправку и межоператорскую доставку почты (STARTTLS / SMTPS) |
| [POP3](./08-mail-files-and-ot/pop3.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Скачивает письма на одно устройство по TCP 995/110 |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Защищает / шифрует | [POP3](./08-mail-files-and-ot/pop3.md) | Шифрует логин, пароль и содержимое скачиваемых писем |
| [IMAP](./08-mail-files-and-ot/imap.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Синхронизирует папки и флаги писем на сервере по TCP 993/143 |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Защищает / шифрует | [IMAP](./08-mail-files-and-ot/imap.md) | Обеспечивает защищённый доступ к почтовому ящику (IMAPS / STARTTLS) |
| [IMAP](./08-mail-files-and-ot/imap.md) | Эволюция / альтернатива | [POP3](./08-mail-files-and-ot/pop3.md) | Синхронизация ящика на сервере (несколько устройств) против скачивания и удаления |
| [SMTP](./08-mail-files-and-ot/smtp.md) | Эволюция / альтернатива | [IMAP](./08-mail-files-and-ot/imap.md) | SMTP отправляет исходящую почту, IMAP читает и синхронизирует входящую |
| [FTP](./08-mail-files-and-ot/ftp.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Открывает управляющий TCP-канал (порт 21) и отдельный канал на каждый файл |
| [TLS/SSL](./07-security-and-vpn/tls.md) | Защищает / шифрует | [FTP](./08-mail-files-and-ot/ftp.md) | FTPS добавляет шифрование TLS к устаревшему открытому FTP |
| [SSH](./07-security-and-vpn/ssh.md) | Эволюция / альтернатива | [FTP](./08-mail-files-and-ot/ftp.md) | SFTP поверх SSH — современная безопасная замена открытому FTP |
| [SMB](./08-mail-files-and-ot/smb.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Мультиплексирует доступ к общим папкам и файлам в одном соединении TCP 445 |
| [FTP](./08-mail-files-and-ot/ftp.md) | Эволюция / альтернатива | [SMB](./08-mail-files-and-ot/smb.md) | Передача целых файлов через интернет против сетевых папок и дисков в LAN |
| [Modbus](./08-mail-files-and-ot/modbus.md) | Работает поверх | [TCP](./03-transport/tcp.md) | Передаёт команды чтения и записи регистров ПЛК по TCP 502 без встроенной защиты |
| [PPPoE](./01-link-and-access/pppoe.md) | Эволюция / альтернатива | [DHCP](./04-infrastructure-and-naming/dhcp.md) | Вход к провайдеру с логином/паролем (PPPoE) против автоматической аренды адреса (DHCP) |
