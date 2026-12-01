# Глоссарий ключевых сетевых понятий

Сквозные концепции, которые повторяются в разных протоколах курса Protocol Explorer.

## <a id="handshake"></a>Рукопожатие (Handshake)
*Категория: Механизмы связи*

Начальный обмен служебными сообщениями до передачи полезных данных: стороны подтверждают готовность, согласуют параметры и (при шифровании) вырабатывают общие ключи.

**Встречается в протоколах:** [TCP](./03-transport/tcp.md), [TLS/SSL](./07-security-and-vpn/tls.md), [QUIC](./03-transport/quic.md), [Wi-Fi](./01-link-and-access/wifi.md), [WPA3](./01-link-and-access/wpa3.md), [WireGuard](./07-security-and-vpn/wireguard.md), [IPsec](./07-security-and-vpn/ipsec.md), [SSH](./07-security-and-vpn/ssh.md), [RTMP](./06-realtime-and-media/rtmp.md)

## <a id="encapsulation"></a>Инкапсуляция (Слои пакета)
*Категория: Архитектура OSI*

Вложение данных верхнего уровня внутрь заголовков нижнего уровня: HTTP-запрос оборачивается в TLS, затем в сегмент TCP, пакет IP и кадр Ethernet/Wi-Fi.

**Встречается в протоколах:** [Ethernet](./01-link-and-access/ethernet.md), [IP](./02-network-and-routing/ip.md), [TCP](./03-transport/tcp.md), [TLS/SSL](./07-security-and-vpn/tls.md), [HTTP](./05-web-and-proxies/http.md), [PPPoE](./01-link-and-access/pppoe.md), [WireGuard](./07-security-and-vpn/wireguard.md), [IPsec](./07-security-and-vpn/ipsec.md)

## <a id="nat"></a>NAT (Трансляция сетевых адресов)
*Категория: Адресация*

Подмена частного локального адреса устройства (например, 192.168.1.10) на публичный IP-адрес маршрутизатора при выходе в интернет. Усложняет прямые P2P-соединения и VPN.

**Встречается в протоколах:** [IP](./02-network-and-routing/ip.md), [IPv6](./02-network-and-routing/ipv6.md), [WebRTC](./06-realtime-and-media/webrtc.md), [IPsec](./07-security-and-vpn/ipsec.md), [WireGuard](./07-security-and-vpn/wireguard.md), [FTP](./08-mail-files-and-ot/ftp.md)

## <a id="mac"></a>MAC-адрес (48 бит)
*Категория: Канальный уровень*

Уникальный аппаратный идентификатор сетевой карты в локальной сети. Коммутаторы Ethernet строят таблицы соответствия MAC-адресов портам, а Captive Portal запоминает авторизованные устройства по MAC.

**Встречается в протоколах:** [Ethernet](./01-link-and-access/ethernet.md), [Wi-Fi](./01-link-and-access/wifi.md), [DHCP](./04-infrastructure-and-naming/dhcp.md), [IP](./02-network-and-routing/ip.md), [Captive Portal](./01-link-and-access/portal.md)

## <a id="ttl"></a>TTL (Время жизни)
*Категория: Сеть и кэш*

В IP — счётчик прыжков (уменьшается на 1 на каждом маршрутизаторе, спасая сеть от петель и позволяя работать traceroute). В DNS — срок хранения ответа в кэше.

**Встречается в протоколах:** [IP](./02-network-and-routing/ip.md), [ICMP](./02-network-and-routing/icmp.md), [DNS](./04-infrastructure-and-naming/dns.md), [DNSSEC](./04-infrastructure-and-naming/dnssec.md)

## <a id="pki-cert"></a>Сертификат и цепочка доверия (PKI)
*Категория: Безопасность*

Цифровой документ, подписанный доверенным центром сертификации (CA), доказывающий, что сервер действительно владеет доменом. В DNSSEC и EAP-TLS также используется криптографическая цепочка доверия.

**Встречается в протоколах:** [TLS/SSL](./07-security-and-vpn/tls.md), [HTTPS](./05-web-and-proxies/https.md), [DNS over HTTPS](./04-infrastructure-and-naming/doh.md), [DNSSEC](./04-infrastructure-and-naming/dnssec.md), [RADIUS](./01-link-and-access/radius.md), [IPsec](./07-security-and-vpn/ipsec.md), [Reverse Proxy](./05-web-and-proxies/reverse.md)

## <a id="sni"></a>SNI (Server Name Indication)
*Категория: Безопасность*

Поле в первом сообщении TLS Client Hello, в котором браузер называет нужный домен, чтобы сервер выбрал правильный сертификат. Даже при HTTPS и DoH открытый SNI остаётся видимым в сети.

**Встречается в протоколах:** [TLS/SSL](./07-security-and-vpn/tls.md), [HTTPS](./05-web-and-proxies/https.md), [DNS over HTTPS](./04-infrastructure-and-naming/doh.md), [QUIC](./03-transport/quic.md), [Reverse Proxy](./05-web-and-proxies/reverse.md)

## <a id="ports"></a>Порты и мультиплексирование
*Категория: Транспорт*

16-битные номера (например, 80 для HTTP, 443 для HTTPS, 53 для DNS, 22 для SSH), позволяющие одному компьютеру одновременно вести десятки разных сетевых соединений.

**Встречается в протоколах:** [TCP](./03-transport/tcp.md), [UDP](./03-transport/udp.md), [QUIC](./03-transport/quic.md), [HTTP](./05-web-and-proxies/http.md), [HTTPS](./05-web-and-proxies/https.md), [DNS](./04-infrastructure-and-naming/dns.md), [SSH](./07-security-and-vpn/ssh.md), [SOCKS5](./05-web-and-proxies/socks.md)

## <a id="sae"></a>SAE (Dragonfly) и 4-шаговое рукопожатие
*Категория: Безопасность Wi-Fi*

Механизм подтверждения пароля Wi-Fi в WPA3, устойчивый к офлайн-перебору перехваченных пакетов. После проверки пароля (или EAP в Enterprise) выполняется 4-шаговое рукопожатие для генерации сеансовых ключей.

**Встречается в протоколах:** [Wi-Fi](./01-link-and-access/wifi.md), [WPA3](./01-link-and-access/wpa3.md), [RADIUS](./01-link-and-access/radius.md)

## <a id="slaac"></a>SLAAC и поиск соседей (NDP)
*Категория: Адресация IPv6*

Автоматическая настройка глобального IPv6-адреса самим устройством на основе объявлений маршрутизатора без DHCP-сервера; заменяет устаревший широковещательный ARP.

**Встречается в протоколах:** [IPv6](./02-network-and-routing/ipv6.md), [DHCP](./04-infrastructure-and-naming/dhcp.md), [ICMP](./02-network-and-routing/icmp.md)

## <a id="bgp-as"></a>Автономная система (AS)
*Категория: Маршрутизация*

Крупная независимая сеть (провайдер, облако, университет) со своим уникальным номером AS. Протокол BGP связывает десятки тысяч AS в единый интернет.

**Встречается в протоколах:** [BGP](./02-network-and-routing/bgp.md), [IP](./02-network-and-routing/ip.md)

## <a id="sdp-ice-rtp"></a>SDP, ICE/STUN и RTP/SRTP
*Категория: Медиапотоки*

Стек реального времени: SDP описывает кодеки (Opus, H.264, G.711), ICE/STUN находит прямой путь через NAT, а RTP (или зашифрованный SRTP) несёт сами аудио- и видеокадры.

**Встречается в протоколах:** [WebRTC](./06-realtime-and-media/webrtc.md), [SIP](./06-realtime-and-media/sip.md), [RTSP](./06-realtime-and-media/rtsp.md), [UDP](./03-transport/udp.md)

## <a id="multicast"></a>Мультикаст (Групповая рассылка)
*Категория: Сетевой уровень*

Отправка одного потока данных на групповой адрес (224.0.0.0–239.255.255.255): маршрутизаторы и коммутаторы копируют поток только подписчикам, экономя полосу для IPTV.

**Встречается в протоколах:** [IGMP](./02-network-and-routing/igmp.md), [IP](./02-network-and-routing/ip.md), [Ethernet](./01-link-and-access/ethernet.md), [UDP](./03-transport/udp.md)

## <a id="tls-offload"></a>Разгрузка TLS (TLS Offloading)
*Категория: Архитектура веба*

Завершение зашифрованного HTTPS-соединения на обратном прокси (nginx, HAProxy, балансировщик) перед парком серверов приложений, чтобы упростить управление сертификатами и балансировку.

**Встречается в протоколах:** [Reverse Proxy](./05-web-and-proxies/reverse.md), [HTTPS](./05-web-and-proxies/https.md), [TLS/SSL](./07-security-and-vpn/tls.md), [HTTP](./05-web-and-proxies/http.md)

## <a id="tunneling"></a>Туннелирование трафика
*Категория: Защита и прокси*

Упаковка пакетов или потока одного протокола внутрь другого канала — для приватности (WireGuard, IPsec), обхода ограничений (HTTP CONNECT, SOCKS5) или подключения к провайдеру (PPPoE).

**Встречается в протоколах:** [WireGuard](./07-security-and-vpn/wireguard.md), [IPsec](./07-security-and-vpn/ipsec.md), [HTTP Proxy](./05-web-and-proxies/proxy.md), [SOCKS5](./05-web-and-proxies/socks.md), [SSH](./07-security-and-vpn/ssh.md), [PPPoE](./01-link-and-access/pppoe.md)

## <a id="ot-plaintext"></a>Открытый текст и унаследованные протоколы
*Категория: Риски безопасности*

Ранние протоколы (HTTP, DNS, FTP, промышленный Modbus 1979 года) создавались без шифрования и аутентификации — сегодня их защищают обёртками TLS/VPN или изолируют в отдельных сетях.

**Встречается в протоколах:** [Modbus](./08-mail-files-and-ot/modbus.md), [FTP](./08-mail-files-and-ot/ftp.md), [HTTP](./05-web-and-proxies/http.md), [DNS](./04-infrastructure-and-naming/dns.md), [Captive Portal](./01-link-and-access/portal.md), [TLS/SSL](./07-security-and-vpn/tls.md)

