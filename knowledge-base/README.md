# База знаний: Атлас сетевых протоколов

Систематизированная база знаний по материалам интерактивного курса [Protocol Explorer](https://protocol-explorer-alpha.vercel.app/). Охватывает **39 сетевых протоколов**, объединённых в **8 тематических разделов**, распределённых по **7 уровням модели OSI** и связанных графом из **82 семантических связей**.

## Навигация по справочным материалам

- [Модель OSI и распределение протоколов по уровням](./osi-model.md)
- [Карта взаимосвязей и Mermaid-схемы стека](./relationships.md)
- [Глоссарий ключевых сетевых понятий](./glossary.md)
- [Рекомендуемые маршруты изучения](./learning-paths.md)

## Тематические разделы

### 01. [Канальный уровень и доступ к сети](./01-link-and-access/README.md)

Физическое и канальное подключение устройства к локальной сети или провайдеру: коммутация кадров Ethernet, беспроводной Wi-Fi, защита WPA3, корпоративный 802.1X/RADIUS, широкополосный PPPoE и гостевые порталы входа.

**Протоколы (6):** [Ethernet](./01-link-and-access/ethernet.md), [Wi-Fi](./01-link-and-access/wifi.md), [WPA3](./01-link-and-access/wpa3.md), [RADIUS](./01-link-and-access/radius.md), [PPPoE](./01-link-and-access/pppoe.md), [Captive Portal](./01-link-and-access/portal.md)

### 02. [Сетевой уровень, маршрутизация и диагностика](./02-network-and-routing/README.md)

Логическая адресация и доставка пакетов между сетями: IPv4 и современная автонастройка IPv6, межсетевая маршрутизация интернета BGP, диагностика через ICMP (ping, traceroute) и групповая доставка IGMP.

**Протоколы (5):** [IP](./02-network-and-routing/ip.md), [IPv6](./02-network-and-routing/ipv6.md), [BGP](./02-network-and-routing/bgp.md), [ICMP](./02-network-and-routing/icmp.md), [IGMP](./02-network-and-routing/igmp.md)

### 03. [Транспортный уровень](./03-transport/README.md)

Доставка данных между конкретными приложениями на конечных узлах: надёжный поток TCP с повторами и контролем перегрузки, быстрые датаграммы UDP и современный мультиплексированный транспорт QUIC (HTTP/3).

**Протоколы (3):** [TCP](./03-transport/tcp.md), [UDP](./03-transport/udp.md), [QUIC](./03-transport/quic.md)

### 04. [Имена, автонастройка и синхронизация времени](./04-infrastructure-and-naming/README.md)

Базовые службы, без которых интернет не может работать: преобразование доменных имён DNS, его защита через DoH и криптографические подписи DNSSEC, автоматическая выдача адресов DHCP и точное время NTP.

**Протоколы (5):** [DNS](./04-infrastructure-and-naming/dns.md), [DNS over HTTPS](./04-infrastructure-and-naming/doh.md), [DNSSEC](./04-infrastructure-and-naming/dnssec.md), [DHCP](./04-infrastructure-and-naming/dhcp.md), [NTP](./04-infrastructure-and-naming/ntp.md)

### 05. [Веб-протоколы и проксирование](./05-web-and-proxies/README.md)

Обмен ресурсами и событиями в вебе, а также промежуточные узлы управления трафиком: HTTP, защищённый HTTPS, двусторонние соединения WebSocket, прямые HTTP-прокси, универсальный SOCKS5 и обратные прокси с разгрузкой TLS.

**Протоколы (6):** [HTTP](./05-web-and-proxies/http.md), [HTTPS](./05-web-and-proxies/https.md), [WebSocket](./05-web-and-proxies/websocket.md), [HTTP Proxy](./05-web-and-proxies/proxy.md), [SOCKS5](./05-web-and-proxies/socks.md), [Reverse Proxy](./05-web-and-proxies/reverse.md)

### 06. [Коммуникации реального времени и медиа](./06-realtime-and-media/README.md)

Передача голоса, видеозвонков, камер наблюдения и прямых трансляций: браузерные звонки P2P по WebRTC, IP-телефония SIP, управление потоками IP-камер RTSP и загрузка стримов RTMP.

**Протоколы (4):** [WebRTC](./06-realtime-and-media/webrtc.md), [SIP](./06-realtime-and-media/sip.md), [RTSP](./06-realtime-and-media/rtsp.md), [RTMP](./06-realtime-and-media/rtmp.md)

### 07. [Шифрование, удалённый доступ и VPN](./07-security-and-vpn/README.md)

Криптографическая защита трафика и туннелирование: базовый слой шифрования TLS/SSL, безопасное администрирование SSH, быстрый современный VPN WireGuard и корпоративный стандарт туннелирования IPsec.

**Протоколы (4):** [TLS/SSL](./07-security-and-vpn/tls.md), [SSH](./07-security-and-vpn/ssh.md), [WireGuard](./07-security-and-vpn/wireguard.md), [IPsec](./07-security-and-vpn/ipsec.md)

### 08. [Электронная почта, файлы и промышленные сети](./08-mail-files-and-ot/README.md)

Классические прикладные протоколы обмена сообщениями и файлами, а также управление оборудованием: отправка и чтение почты (SMTP, POP3, IMAP), передача и общий доступ к файлам (FTP, SMB) и промышленный Modbus.

**Протоколы (6):** [SMTP](./08-mail-files-and-ot/smtp.md), [POP3](./08-mail-files-and-ot/pop3.md), [IMAP](./08-mail-files-and-ot/imap.md), [FTP](./08-mail-files-and-ot/ftp.md), [SMB](./08-mail-files-and-ot/smb.md), [Modbus](./08-mail-files-and-ot/modbus.md)

