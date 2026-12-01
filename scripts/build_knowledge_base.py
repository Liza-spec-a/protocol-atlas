#!/usr/bin/env python3
"""
Генератор структурированной базы знаний и датасета для веб-атласа Protocol Atlas.
Формирует:
  - data/protocols.json (машиночитаемая база знаний)
  - assets/data.js (данные для интерактивного сайта)
  - knowledge-base/** (иерархия папок и взаимосвязанных Markdown-заметок)
"""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "protocols.json"

DOMAINS = [
    {
        "id": "link-access",
        "folder": "01-link-and-access",
        "order": 1,
        "name": "Канальный уровень и доступ к сети",
        "shortName": "Доступ и каналы",
        "accent": "#4F46E5",
        "accentSoft": "rgba(79, 70, 229, 0.10)",
        "description": "Физическое и канальное подключение устройства к локальной сети или провайдеру: коммутация кадров Ethernet, беспроводной Wi-Fi, защита WPA3, корпоративный 802.1X/RADIUS, широкополосный PPPoE и гостевые порталы входа.",
        "protocols": ["ethernet", "wifi", "wpa3", "radius", "pppoe", "portal"],
    },
    {
        "id": "network-routing",
        "folder": "02-network-and-routing",
        "order": 2,
        "name": "Сетевой уровень, маршрутизация и диагностика",
        "shortName": "Сеть и маршруты",
        "accent": "#0284C7",
        "accentSoft": "rgba(2, 132, 199, 0.10)",
        "description": "Логическая адресация и доставка пакетов между сетями: IPv4 и современная автонастройка IPv6, межсетевая маршрутизация интернета BGP, диагностика через ICMP (ping, traceroute) и групповая доставка IGMP.",
        "protocols": ["ip", "ipv6", "bgp", "icmp", "igmp"],
    },
    {
        "id": "transport",
        "folder": "03-transport",
        "order": 3,
        "name": "Транспортный уровень",
        "shortName": "Транспорт",
        "accent": "#059669",
        "accentSoft": "rgba(5, 150, 105, 0.10)",
        "description": "Доставка данных между конкретными приложениями на конечных узлах: надёжный поток TCP с повторами и контролем перегрузки, быстрые датаграммы UDP и современный мультиплексированный транспорт QUIC (HTTP/3).",
        "protocols": ["tcp", "udp", "quic"],
    },
    {
        "id": "naming-infra",
        "folder": "04-infrastructure-and-naming",
        "order": 4,
        "name": "Имена, автонастройка и синхронизация времени",
        "shortName": "Имена и время",
        "accent": "#D97706",
        "accentSoft": "rgba(217, 119, 6, 0.10)",
        "description": "Базовые службы, без которых интернет не может работать: преобразование доменных имён DNS, его защита через DoH и криптографические подписи DNSSEC, автоматическая выдача адресов DHCP и точное время NTP.",
        "protocols": ["dns", "doh", "dnssec", "dhcp", "ntp"],
    },
    {
        "id": "web-proxies",
        "folder": "05-web-and-proxies",
        "order": 5,
        "name": "Веб-протоколы и проксирование",
        "shortName": "Веб и прокси",
        "accent": "#7C3AED",
        "accentSoft": "rgba(124, 58, 237, 0.10)",
        "description": "Обмен ресурсами и событиями в вебе, а также промежуточные узлы управления трафиком: HTTP, защищённый HTTPS, двусторонние соединения WebSocket, прямые HTTP-прокси, универсальный SOCKS5 и обратные прокси с разгрузкой TLS.",
        "protocols": ["http", "https", "websocket", "proxy", "socks", "reverse"],
    },
    {
        "id": "realtime-media",
        "folder": "06-realtime-and-media",
        "order": 6,
        "name": "Коммуникации реального времени и медиа",
        "shortName": "Медиа и звонки",
        "accent": "#E11D48",
        "accentSoft": "rgba(225, 29, 72, 0.10)",
        "description": "Передача голоса, видеозвонков, камер наблюдения и прямых трансляций: браузерные звонки P2P по WebRTC, IP-телефония SIP, управление потоками IP-камер RTSP и загрузка стримов RTMP.",
        "protocols": ["webrtc", "sip", "rtsp", "rtmp"],
    },
    {
        "id": "security-vpn",
        "folder": "07-security-and-vpn",
        "order": 7,
        "name": "Шифрование, удалённый доступ и VPN",
        "shortName": "Защита и VPN",
        "accent": "#0D9488",
        "accentSoft": "rgba(13, 148, 136, 0.10)",
        "description": "Криптографическая защита трафика и туннелирование: базовый слой шифрования TLS/SSL, безопасное администрирование SSH, быстрый современный VPN WireGuard и корпоративный стандарт туннелирования IPsec.",
        "protocols": ["tls", "ssh", "wireguard", "ipsec"],
    },
    {
        "id": "mail-files-ot",
        "folder": "08-mail-files-and-ot",
        "order": 8,
        "name": "Электронная почта, файлы и промышленные сети",
        "shortName": "Почта, файлы, OT",
        "accent": "#EA580C",
        "accentSoft": "rgba(234, 88, 12, 0.10)",
        "description": "Классические прикладные протоколы обмена сообщениями и файлами, а также управление оборудованием: отправка и чтение почты (SMTP, POP3, IMAP), передача и общий доступ к файлам (FTP, SMB) и промышленный Modbus.",
        "protocols": ["smtp", "pop3", "imap", "ftp", "smb", "modbus"],
    },
]

OSI_LAYERS = [
    {
        "layer": 7,
        "name": "Прикладной",
        "enName": "Application",
        "pdu": "Данные (Сообщения)",
        "color": "#7C3AED",
        "role": "Непосредственное взаимодействие с пользовательскими приложениями и сетевыми сервисами: веб, почта, DNS, звонки, файлы, маршрутизация BGP и промышленное управление.",
    },
    {
        "layer": 6,
        "name": "Представления",
        "enName": "Presentation",
        "pdu": "Зашифрованные / закодированные данные",
        "color": "#0D9488",
        "role": "Преобразование форматов, сжатие и криптографическая защита данных перед передачей — в современном стеке эту роль чаще всего выполняет TLS/SSL.",
    },
    {
        "layer": 5,
        "name": "Сеансовый",
        "enName": "Session",
        "pdu": "Сеансы / туннели",
        "color": "#9333EA",
        "role": "Установление, поддержание и ретрансляция сетевых сеансов поверх транспортного уровня — классический пример в каталоге это универсальный прокси SOCKS5.",
    },
    {
        "layer": 4,
        "name": "Транспортный",
        "enName": "Transport",
        "pdu": "Сегменты (TCP) / Датаграммы (UDP)",
        "color": "#059669",
        "role": "Доставка данных между конкретными портами приложений: гарантированный порядок и повторы (TCP), минимальная задержка без состояния (UDP) или независимые зашифрованные потоки (QUIC).",
    },
    {
        "layer": 3,
        "name": "Сетевой",
        "enName": "Network",
        "pdu": "Пакеты (Packets)",
        "color": "#0284C7",
        "role": "Логическая адресация (IPv4 / IPv6), маршрутизация пакетов между сетями, диагностика (ICMP), подписка на мультикаст (IGMP) и туннелирование IP-трафика через VPN (WireGuard, IPsec).",
    },
    {
        "layer": 2,
        "name": "Канальный",
        "enName": "Data Link",
        "pdu": "Кадры (Frames)",
        "color": "#4F46E5",
        "role": "Передача кадров между соседними узлами внутри одного сегмента сети по MAC-адресам: проводной Ethernet, радиоканал Wi-Fi (WPA2/WPA3), контроль доступа 802.1X/RADIUS и инкапсуляция PPPoE.",
    },
    {
        "layer": 1,
        "name": "Физический",
        "enName": "Physical",
        "pdu": "Биты (Сигналы)",
        "color": "#64748B",
        "role": "Передача сырых битов в виде электрических импульсов по витой паре, световых сигналов по оптоволокну или радиоволн Wi-Fi. Служит фундаментом для всех протоколов уровня 2.",
    },
]

# Метаданные для быстрого сканирования, фильтров и сравнительной таблицы
META_OVERRIDES = {
    "http":      {"ports": "TCP 80", "transport": "TCP", "security": "plaintext", "rfc": "RFC 9110, 9112"},
    "https":     {"ports": "TCP 443", "transport": "TCP + TLS 1.3", "security": "encrypted", "rfc": "RFC 9110, 8446"},
    "websocket": {"ports": "TCP 80 / 443", "transport": "TCP (Upgrade из HTTP)", "security": "optional", "rfc": "RFC 6455"},
    "webrtc":    {"ports": "Динамический UDP", "transport": "UDP (SRTP + DTLS)", "security": "encrypted", "rfc": "W3C, RFC 8825"},
    "sip":       {"ports": "UDP/TCP 5060", "transport": "UDP / TCP (+ RTP)", "security": "optional", "rfc": "RFC 3261"},
    "rtsp":      {"ports": "TCP 554", "transport": "TCP управление + RTP", "security": "optional", "rfc": "RFC 2326, 7826"},
    "rtmp":      {"ports": "TCP 1935", "transport": "TCP (RTMPS с TLS)", "security": "optional", "rfc": "Adobe RTMP Spec"},
    "quic":      {"ports": "UDP 443", "transport": "UDP + встроенный TLS 1.3", "security": "encrypted", "rfc": "RFC 9000, 9114"},
    "tcp":       {"ports": "Порты 1–65535", "transport": "Поверх IP (протокол 6)", "security": "infra", "rfc": "RFC 9293"},
    "udp":       {"ports": "Порты 1–65535", "transport": "Поверх IP (протокол 17)", "security": "infra", "rfc": "RFC 768"},
    "ip":        {"ports": "— (L3)", "transport": "Поверх L2 (Ethernet/Wi-Fi)", "security": "infra", "rfc": "RFC 791"},
    "bgp":       {"ports": "TCP 179", "transport": "TCP", "security": "infra", "rfc": "RFC 4271"},
    "ipv6":      {"ports": "— (L3)", "transport": "Поверх L2 (+ ICMPv6)", "security": "infra", "rfc": "RFC 8200, 4861"},
    "dns":       {"ports": "UDP/TCP 53", "transport": "UDP (TCP для больших)", "security": "plaintext", "rfc": "RFC 1034, 1035"},
    "doh":       {"ports": "TCP 443", "transport": "HTTPS (TLS)", "security": "encrypted", "rfc": "RFC 8484"},
    "dnssec":    {"ports": "UDP/TCP 53", "transport": "Расширение DNS", "security": "encrypted", "rfc": "RFC 4033–4035"},
    "dhcp":      {"ports": "UDP 67 / 68", "transport": "UDP (Broadcast)", "security": "plaintext", "rfc": "RFC 2131, 2132"},
    "icmp":      {"ports": "— (IP proto 1)", "transport": "Внутри IP", "security": "infra", "rfc": "RFC 792, 4443"},
    "igmp":      {"ports": "— (IP proto 2)", "transport": "Внутри IP", "security": "infra", "rfc": "RFC 2236, 3376"},
    "ntp":       {"ports": "UDP 123", "transport": "UDP", "security": "plaintext", "rfc": "RFC 5905"},
    "ethernet":  {"ports": "— (L2 MAC)", "transport": "Физическая среда (L1)", "security": "infra", "rfc": "IEEE 802.3"},
    "pppoe":     {"ports": "— (EtherType 0x8863)", "transport": "Поверх Ethernet", "security": "plaintext", "rfc": "RFC 2516, 1661"},
    "wifi":      {"ports": "— (L2 802.11)", "transport": "Радиоканал (WPA2 AES)", "security": "encrypted", "rfc": "IEEE 802.11-2020"},
    "wpa3":      {"ports": "— (L2 802.11)", "transport": "Радиоканал (SAE + AES)", "security": "encrypted", "rfc": "IEEE 802.11, RFC 7664"},
    "radius":    {"ports": "UDP 1812", "transport": "EAPoL (L2) + UDP", "security": "encrypted", "rfc": "RFC 2865, 5216"},
    "portal":    {"ports": "TCP 80 / 443", "transport": "HTTP + DHCP опция 114", "security": "plaintext", "rfc": "RFC 8952, 8910"},
    "smtp":      {"ports": "TCP 587 / 465 / 25", "transport": "TCP (+ STARTTLS/TLS)", "security": "optional", "rfc": "RFC 5321, 6409"},
    "pop3":      {"ports": "TCP 995 / 110", "transport": "TCP (+ TLS/STLS)", "security": "optional", "rfc": "RFC 1939"},
    "imap":      {"ports": "TCP 993 / 143", "transport": "TCP (+ TLS/STARTTLS)", "security": "optional", "rfc": "RFC 9051, 3501"},
    "ftp":       {"ports": "TCP 21 + данные", "transport": "Два TCP-канала", "security": "plaintext", "rfc": "RFC 959"},
    "smb":       {"ports": "TCP 445", "transport": "TCP (SMB 3.1.1)", "security": "optional", "rfc": "MS-SMB2"},
    "ssh":       {"ports": "TCP 22", "transport": "TCP + встроенное шифр.", "security": "encrypted", "rfc": "RFC 4251–4254"},
    "tls":       {"ports": "Порт приложения", "transport": "Между TCP и L7", "security": "encrypted", "rfc": "RFC 8446"},
    "proxy":     {"ports": "TCP 8080 / 3128", "transport": "TCP (HTTP + CONNECT)", "security": "optional", "rfc": "RFC 9110 §9.3.6"},
    "socks":     {"ports": "TCP 1080", "transport": "TCP (туннель TCP/UDP)", "security": "optional", "rfc": "RFC 1928, 1929"},
    "reverse":   {"ports": "TCP 443 → бэкенд", "transport": "HTTPS снаружи / HTTP внутри", "security": "encrypted", "rfc": "nginx / HAProxy"},
    "wireguard": {"ports": "UDP 51820", "transport": "UDP (L3 VPN-туннель)", "security": "encrypted", "rfc": "WireGuard Whitepaper"},
    "ipsec":     {"ports": "UDP 500/4500, ESP 50", "transport": "IP (IKEv2 + ESP)", "security": "encrypted", "rfc": "RFC 7296, 4303"},
    "modbus":    {"ports": "TCP 502", "transport": "TCP (открытый текст)", "security": "plaintext", "rfc": "Modbus.org Spec"},
}

# Направленный граф семантических связей между протоколами
# Типы: runs_over (работает поверх), secures (защищает/шифрует), uses (использует), compares (эволюция / альтернатива)
RELATIONS = [
    # Канальный и сетевой фундамент
    {"from": "pppoe",     "to": "ethernet",  "type": "runs_over", "label": "Инкапсулирует PPP-сеансы внутри кадров Ethernet"},
    {"from": "wpa3",      "to": "wifi",      "type": "secures",   "label": "Заменяет рукопожатие WPA2 на устойчивый к перебору SAE"},
    {"from": "radius",    "to": "wifi",      "type": "secures",   "label": "Обеспечивает индивидуальный вход пользователей (802.1X Enterprise)"},
    {"from": "ip",        "to": "ethernet",  "type": "runs_over", "label": "Передаётся внутри кадров Ethernet в проводных локальных сетях"},
    {"from": "ip",        "to": "wifi",      "type": "runs_over", "label": "Передаётся внутри кадров 802.11 в беспроводных сетях"},
    {"from": "ip",        "to": "pppoe",     "type": "runs_over", "label": "Доставляется через PPPoE-сеанс от домашнего маршрутизатора к провайдеру"},
    {"from": "ipv6",      "to": "ethernet",  "type": "runs_over", "label": "Переносится кадрами Ethernet с поиском соседей вместо ARP"},
    {"from": "ipv6",      "to": "wifi",      "type": "runs_over", "label": "Настраивает адрес самостоятельно по SLAAC в беспроводных сетях"},
    {"from": "ipv6",      "to": "ip",        "type": "compares",  "label": "128-битный преемник IPv4, устраняющий дефицит адресов и нужду в NAT"},
    {"from": "icmp",      "to": "ip",        "type": "runs_over", "label": "Вложен напрямую в IP-пакеты (протокол 1) для диагностики и ошибок"},
    {"from": "ipv6",      "to": "icmp",      "type": "uses",      "label": "Использует ICMPv6 (Neighbor Discovery и Router Advertisement) для автонастройки"},
    {"from": "igmp",      "to": "ip",        "type": "runs_over", "label": "Вложен в IP (протокол 2) для управления подписками на мультикаст"},
    {"from": "igmp",      "to": "ethernet",  "type": "uses",      "label": "Коммутаторы отслеживают IGMP-отчёты, чтобы слать ТВ-поток только нужным портам"},
    {"from": "ethernet",  "to": "wifi",      "type": "compares",  "label": "Проводная коммутация 802.3 против беспроводной среды 802.11"},

    # Транспорт поверх IP
    {"from": "tcp",       "to": "ip",        "type": "runs_over", "label": "Превращает IP-пакеты в надёжный упорядоченный поток байтов"},
    {"from": "udp",       "to": "ip",        "type": "runs_over", "label": "Отправляет лёгкие независимые датаграммы поверх IP без повторов"},
    {"from": "quic",      "to": "udp",       "type": "runs_over", "label": "Реализует надёжные независимые потоки и TLS 1.3 поверх UDP"},
    {"from": "quic",      "to": "tcp",       "type": "compares",  "label": "Устраняет блокировку начала очереди (HoL) и ускоряет рукопожатие до 1 RTT"},
    {"from": "tcp",       "to": "udp",       "type": "compares",  "label": "Гарантированная доставка и порядок против минимальной задержки"},
    {"from": "bgp",       "to": "tcp",       "type": "runs_over", "label": "Устанавливает долгие сеансы обмена таблицами маршрутов по TCP 179"},
    {"from": "bgp",       "to": "ip",        "type": "uses",      "label": "Объявляет префиксы IP-сетей между автономными системами интернета"},

    # Инфраструктура: DNS, DHCP, NTP
    {"from": "dns",       "to": "udp",       "type": "runs_over", "label": "Короткие запросы и ответы идут по UDP 53 (TCP при больших ответах)"},
    {"from": "doh",       "to": "https",     "type": "runs_over", "label": "Отправляет стандартные DNS-сообщения внутри зашифрованного HTTPS-соединения"},
    {"from": "doh",       "to": "dns",       "type": "secures",   "label": "Скрывает запрашиваемые доменные имена от локальной сети и провайдера"},
    {"from": "dnssec",    "to": "dns",       "type": "secures",   "label": "Подписывает DNS-записи цепочкой доверия от корня для защиты от подделки"},
    {"from": "doh",       "to": "dnssec",    "type": "compares",  "label": "DoH шифрует канал от подслушивания, DNSSEC доказывает подлинность ответа"},
    {"from": "dhcp",      "to": "udp",       "type": "runs_over", "label": "Использует широковещательные UDP-пакеты (порты 67 и 68) для выдачи адреса"},
    {"from": "dhcp",      "to": "ethernet",  "type": "uses",      "label": "Выдаёт IP-настройки по MAC-адресу нового устройства в локальной сети"},
    {"from": "ipv6",      "to": "dhcp",      "type": "compares",  "label": "SLAAC в IPv6 позволяет получить адрес без DHCP-сервера"},
    {"from": "ntp",       "to": "udp",       "type": "runs_over", "label": "Обменивается 48-байтными временными метками по UDP 123"},

    # Защита и VPN
    {"from": "tls",       "to": "tcp",       "type": "runs_over", "label": "Добавляет шифрование и проверку сертификата поверх TCP-соединения"},
    {"from": "tls",       "to": "ntp",       "type": "uses",      "label": "Проверка срока действия сертификатов требует точных системных часов"},
    {"from": "ssh",       "to": "tcp",       "type": "runs_over", "label": "Создаёт зашифрованный канал удалённого доступа по TCP 22"},
    {"from": "wireguard", "to": "udp",       "type": "runs_over", "label": "Переносит зашифрованные IP-пакеты в компактном VPN-туннеле по UDP 51820"},
    {"from": "wireguard", "to": "ip",        "type": "secures",   "label": "Шифрует весь исходящий IP-трафик устройства через VPN-сервер"},
    {"from": "ipsec",     "to": "ip",        "type": "secures",   "label": "Защищает IP-пакеты с помощью согласования IKEv2 и шифрования ESP"},
    {"from": "ipsec",     "to": "udp",       "type": "uses",      "label": "Использует UDP 500 и 4500 для рукопожатия IKEv2 и обхода NAT"},
    {"from": "wireguard", "to": "ipsec",     "type": "compares",  "label": "Минималистичная криптография и 1 RTT против гибкого корпоративного стандарта IKEv2"},
    {"from": "wpa3",      "to": "radius",    "type": "compares",  "label": "Домашний WPA3-Personal с общим паролем против корпоративного 802.1X Enterprise"},

    # Веб и прокси
    {"from": "http",      "to": "tcp",       "type": "runs_over", "label": "Передаёт текстовые запросы и ответы веб-страниц по TCP 80"},
    {"from": "http",      "to": "dns",       "type": "uses",      "label": "Узнаёт IP-адрес сайта по доменному имени перед открытием соединения"},
    {"from": "https",     "to": "tls",       "type": "runs_over", "label": "Оборачивает HTTP-трафик в защищённый канал TLS 1.3"},
    {"from": "https",     "to": "http",      "type": "secures",   "label": "Защищает веб-обмен от подслушивания и подмены в сети"},
    {"from": "https",     "to": "dns",       "type": "uses",      "label": "Разрешает имя хоста до установки TCP и TLS-соединения"},
    {"from": "quic",      "to": "https",     "type": "compares",  "label": "HTTP/3 поверх QUIC — современная замена связки HTTP/2 + TLS + TCP"},
    {"from": "websocket", "to": "http",      "type": "runs_over", "label": "Начинается с HTTP-запроса Upgrade и переключается на двусторонние кадры"},
    {"from": "websocket", "to": "tls",       "type": "uses",      "label": "Защищённый вариант wss:// работает поверх TLS на порту 443"},
    {"from": "portal",    "to": "http",      "type": "runs_over", "label": "Перехватывает открытый HTTP-запрос ОС и перенаправляет на страницу входа"},
    {"from": "portal",    "to": "dhcp",      "type": "uses",      "label": "Опция DHCP 114 позволяет сети заранее сообщить URL страницы входа"},
    {"from": "proxy",     "to": "http",      "type": "runs_over", "label": "Получает веб-страницы от имени клиента и создаёт туннель методом CONNECT"},
    {"from": "proxy",     "to": "tls",       "type": "uses",      "label": "Для HTTPS-сайтов пробрасывает зашифрованный TLS-поток вслепую через CONNECT"},
    {"from": "socks",     "to": "tcp",       "type": "runs_over", "label": "Ретранслирует любые TCP и UDP-соединения на сеансовом уровне (порт 1080)"},
    {"from": "socks",     "to": "ssh",       "type": "uses",      "label": "Команда ssh -D мгновенно поднимает локальный SOCKS5-прокси через SSH-туннель"},
    {"from": "reverse",   "to": "https",     "type": "runs_over", "label": "Принимает внешние HTTPS-подключения и завершает TLS перед серверами приложений"},
    {"from": "reverse",   "to": "http",      "type": "uses",      "label": "Передаёт расшифрованные запросы во внутреннюю сеть с заголовками X-Forwarded-*"},
    {"from": "proxy",     "to": "reverse",   "type": "compares",  "label": "Прямой прокси действует от лица клиента, обратный — защищает и балансирует серверы"},
    {"from": "proxy",     "to": "socks",     "type": "compares",  "label": "HTTP-прокси понимает веб-запросы, SOCKS5 пересылает байты любого протокола"},

    # Медиа и реальное время
    {"from": "webrtc",    "to": "udp",       "type": "runs_over", "label": "Передаёт медиапотоки (SRTP) напрямую между браузерами по UDP"},
    {"from": "webrtc",    "to": "tls",       "type": "uses",      "label": "Использует DTLS (версию TLS для UDP) для обязательного шифрования звонка"},
    {"from": "sip",       "to": "udp",       "type": "runs_over", "label": "Устанавливает голосовые вызовы сигналами INVITE/200/ACK, голос идёт по RTP/UDP"},
    {"from": "webrtc",    "to": "sip",       "type": "compares",  "label": "Браузерный P2P-стек с пробиванием NAT против классической IP-телефонии"},
    {"from": "rtsp",      "to": "tcp",       "type": "runs_over", "label": "Управляет потоком IP-камеры командами SETUP/PLAY/TEARDOWN по TCP 554"},
    {"from": "rtsp",      "to": "udp",       "type": "uses",      "label": "Видео H.264 с камеры часто доставляется по RTP поверх UDP"},
    {"from": "rtmp",      "to": "tcp",       "type": "runs_over", "label": "Загружает живой видеопоток H.264/AAC со стримерского ПО на платформу по TCP 1935"},
    {"from": "tls",       "to": "rtmp",      "type": "secures",   "label": "RTMPS оборачивает загрузку трансляции в TLS"},
    {"from": "rtsp",      "to": "rtmp",      "type": "compares",  "label": "Запрос живого потока с камер (pull) против отправки стрима на платформу (push)"},

    # Почта, файлы и OT
    {"from": "smtp",      "to": "tcp",       "type": "runs_over", "label": "Отправляет и пересылает письма между серверами по TCP (порты 587, 465, 25)"},
    {"from": "smtp",      "to": "dns",       "type": "uses",      "label": "Ищет MX-запись домена получателя, чтобы узнать адрес его почтового сервера"},
    {"from": "tls",       "to": "smtp",      "type": "secures",   "label": "Защищает отправку и межоператорскую доставку почты (STARTTLS / SMTPS)"},
    {"from": "pop3",      "to": "tcp",       "type": "runs_over", "label": "Скачивает письма на одно устройство по TCP 995/110"},
    {"from": "tls",       "to": "pop3",      "type": "secures",   "label": "Шифрует логин, пароль и содержимое скачиваемых писем"},
    {"from": "imap",      "to": "tcp",       "type": "runs_over", "label": "Синхронизирует папки и флаги писем на сервере по TCP 993/143"},
    {"from": "tls",       "to": "imap",      "type": "secures",   "label": "Обеспечивает защищённый доступ к почтовому ящику (IMAPS / STARTTLS)"},
    {"from": "imap",      "to": "pop3",      "type": "compares",  "label": "Синхронизация ящика на сервере (несколько устройств) против скачивания и удаления"},
    {"from": "smtp",      "to": "imap",      "type": "compares",  "label": "SMTP отправляет исходящую почту, IMAP читает и синхронизирует входящую"},
    {"from": "ftp",       "to": "tcp",       "type": "runs_over", "label": "Открывает управляющий TCP-канал (порт 21) и отдельный канал на каждый файл"},
    {"from": "tls",       "to": "ftp",       "type": "secures",   "label": "FTPS добавляет шифрование TLS к устаревшему открытому FTP"},
    {"from": "ssh",       "to": "ftp",       "type": "compares",  "label": "SFTP поверх SSH — современная безопасная замена открытому FTP"},
    {"from": "smb",       "to": "tcp",       "type": "runs_over", "label": "Мультиплексирует доступ к общим папкам и файлам в одном соединении TCP 445"},
    {"from": "ftp",       "to": "smb",       "type": "compares",  "label": "Передача целых файлов через интернет против сетевых папок и дисков в LAN"},
    {"from": "modbus",    "to": "tcp",       "type": "runs_over", "label": "Передаёт команды чтения и записи регистров ПЛК по TCP 502 без встроенной защиты"},
    {"from": "pppoe",     "to": "dhcp",      "type": "compares",  "label": "Вход к провайдеру с логином/паролем (PPPoE) против автоматической аренды адреса (DHCP)"},
]

GLOSSARY = [
    {
        "id": "handshake",
        "term": "Рукопожатие (Handshake)",
        "category": "Механизмы связи",
        "summary": "Начальный обмен служебными сообщениями до передачи полезных данных: стороны подтверждают готовность, согласуют параметры и (при шифровании) вырабатывают общие ключи.",
        "protocols": ["tcp", "tls", "quic", "wifi", "wpa3", "wireguard", "ipsec", "ssh", "rtmp"],
    },
    {
        "id": "encapsulation",
        "term": "Инкапсуляция (Слои пакета)",
        "category": "Архитектура OSI",
        "summary": "Вложение данных верхнего уровня внутрь заголовков нижнего уровня: HTTP-запрос оборачивается в TLS, затем в сегмент TCP, пакет IP и кадр Ethernet/Wi-Fi.",
        "protocols": ["ethernet", "ip", "tcp", "tls", "http", "pppoe", "wireguard", "ipsec"],
    },
    {
        "id": "nat",
        "term": "NAT (Трансляция сетевых адресов)",
        "category": "Адресация",
        "summary": "Подмена частного локального адреса устройства (например, 192.168.1.10) на публичный IP-адрес маршрутизатора при выходе в интернет. Усложняет прямые P2P-соединения и VPN.",
        "protocols": ["ip", "ipv6", "webrtc", "ipsec", "wireguard", "ftp"],
    },
    {
        "id": "mac",
        "term": "MAC-адрес (48 бит)",
        "category": "Канальный уровень",
        "summary": "Уникальный аппаратный идентификатор сетевой карты в локальной сети. Коммутаторы Ethernet строят таблицы соответствия MAC-адресов портам, а Captive Portal запоминает авторизованные устройства по MAC.",
        "protocols": ["ethernet", "wifi", "dhcp", "ip", "portal"],
    },
    {
        "id": "ttl",
        "term": "TTL (Время жизни)",
        "category": "Сеть и кэш",
        "summary": "В IP — счётчик прыжков (уменьшается на 1 на каждом маршрутизаторе, спасая сеть от петель и позволяя работать traceroute). В DNS — срок хранения ответа в кэше.",
        "protocols": ["ip", "icmp", "dns", "dnssec"],
    },
    {
        "id": "pki-cert",
        "term": "Сертификат и цепочка доверия (PKI)",
        "category": "Безопасность",
        "summary": "Цифровой документ, подписанный доверенным центром сертификации (CA), доказывающий, что сервер действительно владеет доменом. В DNSSEC и EAP-TLS также используется криптографическая цепочка доверия.",
        "protocols": ["tls", "https", "doh", "dnssec", "radius", "ipsec", "reverse"],
    },
    {
        "id": "sni",
        "term": "SNI (Server Name Indication)",
        "category": "Безопасность",
        "summary": "Поле в первом сообщении TLS Client Hello, в котором браузер называет нужный домен, чтобы сервер выбрал правильный сертификат. Даже при HTTPS и DoH открытый SNI остаётся видимым в сети.",
        "protocols": ["tls", "https", "doh", "quic", "reverse"],
    },
    {
        "id": "ports",
        "term": "Порты и мультиплексирование",
        "category": "Транспорт",
        "summary": "16-битные номера (например, 80 для HTTP, 443 для HTTPS, 53 для DNS, 22 для SSH), позволяющие одному компьютеру одновременно вести десятки разных сетевых соединений.",
        "protocols": ["tcp", "udp", "quic", "http", "https", "dns", "ssh", "socks"],
    },
    {
        "id": "sae",
        "term": "SAE (Dragonfly) и 4-шаговое рукопожатие",
        "category": "Безопасность Wi-Fi",
        "summary": "Механизм подтверждения пароля Wi-Fi в WPA3, устойчивый к офлайн-перебору перехваченных пакетов. После проверки пароля (или EAP в Enterprise) выполняется 4-шаговое рукопожатие для генерации сеансовых ключей.",
        "protocols": ["wifi", "wpa3", "radius"],
    },
    {
        "id": "slaac",
        "term": "SLAAC и поиск соседей (NDP)",
        "category": "Адресация IPv6",
        "summary": "Автоматическая настройка глобального IPv6-адреса самим устройством на основе объявлений маршрутизатора без DHCP-сервера; заменяет устаревший широковещательный ARP.",
        "protocols": ["ipv6", "dhcp", "icmp"],
    },
    {
        "id": "bgp-as",
        "term": "Автономная система (AS)",
        "category": "Маршрутизация",
        "summary": "Крупная независимая сеть (провайдер, облако, университет) со своим уникальным номером AS. Протокол BGP связывает десятки тысяч AS в единый интернет.",
        "protocols": ["bgp", "ip"],
    },
    {
        "id": "sdp-ice-rtp",
        "term": "SDP, ICE/STUN и RTP/SRTP",
        "category": "Медиапотоки",
        "summary": "Стек реального времени: SDP описывает кодеки (Opus, H.264, G.711), ICE/STUN находит прямой путь через NAT, а RTP (или зашифрованный SRTP) несёт сами аудио- и видеокадры.",
        "protocols": ["webrtc", "sip", "rtsp", "udp"],
    },
    {
        "id": "multicast",
        "term": "Мультикаст (Групповая рассылка)",
        "category": "Сетевой уровень",
        "summary": "Отправка одного потока данных на групповой адрес (224.0.0.0–239.255.255.255): маршрутизаторы и коммутаторы копируют поток только подписчикам, экономя полосу для IPTV.",
        "protocols": ["igmp", "ip", "ethernet", "udp"],
    },
    {
        "id": "tls-offload",
        "term": "Разгрузка TLS (TLS Offloading)",
        "category": "Архитектура веба",
        "summary": "Завершение зашифрованного HTTPS-соединения на обратном прокси (nginx, HAProxy, балансировщик) перед парком серверов приложений, чтобы упростить управление сертификатами и балансировку.",
        "protocols": ["reverse", "https", "tls", "http"],
    },
    {
        "id": "tunneling",
        "term": "Туннелирование трафика",
        "category": "Защита и прокси",
        "summary": "Упаковка пакетов или потока одного протокола внутрь другого канала — для приватности (WireGuard, IPsec), обхода ограничений (HTTP CONNECT, SOCKS5) или подключения к провайдеру (PPPoE).",
        "protocols": ["wireguard", "ipsec", "proxy", "socks", "ssh", "pppoe"],
    },
    {
        "id": "ot-plaintext",
        "term": "Открытый текст и унаследованные протоколы",
        "category": "Риски безопасности",
        "summary": "Ранние протоколы (HTTP, DNS, FTP, промышленный Modbus 1979 года) создавались без шифрования и аутентификации — сегодня их защищают обёртками TLS/VPN или изолируют в отдельных сетях.",
        "protocols": ["modbus", "ftp", "http", "dns", "portal", "tls"],
    },
]

LEARNING_PATHS = [
    {
        "id": "web-journey",
        "title": "Путь одного клика: как открывается сайт",
        "subtitle": "От подключения к Wi-Fi до отрисовки защищённой страницы по HTTP/3",
        "level": "Базовый маршрут",
        "accent": "#4F46E5",
        "steps": ["ethernet", "wifi", "dhcp", "ip", "dns", "tcp", "tls", "http", "https", "quic"],
    },
    {
        "id": "security-privacy",
        "title": "Безопасность, шифрование и приватность",
        "subtitle": "Как интернет доказывает подлинность, скрывает запросы и строит зашифрованные туннели",
        "level": "Фокус на защиту",
        "accent": "#0D9488",
        "steps": ["tls", "https", "doh", "dnssec", "wpa3", "radius", "ssh", "wireguard", "ipsec"],
    },
    {
        "id": "network-core",
        "title": "Анатомия сетей и инфраструктуры",
        "subtitle": "Как маршрутизируется интернет, настраивается IPv6, работают ping, IPTV и точное время",
        "level": "Сетевой инженер",
        "accent": "#0284C7",
        "steps": ["ethernet", "pppoe", "ip", "ipv6", "icmp", "bgp", "igmp", "ntp", "portal"],
    },
    {
        "id": "services-media-ot",
        "title": "Сервисы, медиа, прокси и промышленность",
        "subtitle": "Звонки, стриминг, почта, корпоративные файлы, прокси-архитектура и ПЛК",
        "level": "Прикладные системы",
        "accent": "#E11D48",
        "steps": ["websocket", "webrtc", "sip", "rtsp", "rtmp", "proxy", "socks", "reverse", "smtp", "imap", "pop3", "ftp", "smb", "modbus"],
    },
]

COMPARISONS = [
    {
        "id": "transport-trio",
        "title": "TCP vs UDP vs QUIC",
        "subtitle": "Как выбрать транспортный протокол: надёжность, скорость или мультиплексирование",
        "protocols": ["tcp", "udp", "quic"],
        "takeaway": "TCP гарантирует порядок и доставку, но страдает от задержек при потере пакета (HoL blocking). UDP максимально быстр, оставляя контроль приложению. QUIC объединяет скорость UDP, независимые потоки и встроенный TLS 1.3 за 1 RTT.",
    },
    {
        "id": "vpn-duel",
        "title": "WireGuard vs IPsec",
        "subtitle": "Минималистичный современный VPN против корпоративного стандарта IKEv2 + ESP",
        "protocols": ["wireguard", "ipsec"],
        "takeaway": "WireGuard использует один современный набор криптографии (Curve25519 + ChaCha20-Poly1305) и поднимает туннель за 1 круговой обмен по UDP 51820. IPsec сложнее в согласовании (IKEv2 + NAT-T), но поддерживает сертификаты, EAP и встроен почти во все корпоративные маршрутизаторы.",
    },
    {
        "id": "dns-security",
        "title": "DNS vs DNS over HTTPS vs DNSSEC",
        "subtitle": "Разница между шифрованием канала и криптографической подписью ответов",
        "protocols": ["dns", "doh", "dnssec"],
        "takeaway": "Обычный DNS открыт и не проверяет подлинность. DoH прячет ваши запросы от Wi-Fi и провайдера внутри HTTPS, но не мешает самому резолверу врать. DNSSEC криптографически подписывает ответы от корня, но оставляет запросы видимыми. Максимальную защиту даёт их сочетание.",
    },
    {
        "id": "proxy-types",
        "title": "HTTP Proxy vs SOCKS5 vs Reverse Proxy",
        "subtitle": "Три разные роли прокси-серверов в сети",
        "protocols": ["proxy", "socks", "reverse"],
        "takeaway": "Прямой HTTP-прокси стоит на стороне клиента и понимает веб-запросы (и CONNECT для HTTPS). SOCKS5 работает на сеансовом уровне и без разбора пересылает любой TCP/UDP-трафик. Обратный прокси стоит перед серверами сайта для балансировки нагрузки и разгрузки TLS.",
    },
    {
        "id": "mail-stack",
        "title": "SMTP vs POP3 vs IMAP",
        "subtitle": "Почему для электронной почты нужны отдельные протоколы отправки и чтения",
        "protocols": ["smtp", "pop3", "imap"],
        "takeaway": "SMTP всегда отвечает за отправку и пересылку писем между серверами. Для чтения раньше использовали POP3 (скачать на одно устройство и удалить с сервера), а сегодня стандартом стал IMAP, который хранит папки и статусы писем синхронизированными на сервере.",
    },
    {
        "id": "wifi-security",
        "title": "Wi-Fi (WPA2) vs WPA3 vs RADIUS (802.1X)",
        "subtitle": "Эволюция защиты беспроводных сетей от дома до корпорации",
        "protocols": ["wifi", "wpa3", "radius"],
        "takeaway": "WPA2-Personal уязвим к офлайн-перебору перехваченного 4-шагового рукопожатия. WPA3-Personal решает это протоколом SAE и защищает кадры управления. В офисах и вузах 802.1X/RADIUS вообще убирает общий пароль, выдавая уникальные ключи каждому пользователю.",
    },
    {
        "id": "realtime-media",
        "title": "WebRTC vs SIP vs RTSP vs RTMP",
        "subtitle": "Четыре протокола для живого видео и голоса — под разные задачи",
        "protocols": ["webrtc", "sip", "rtsp", "rtmp"],
        "takeaway": "WebRTC создан для браузерных P2P-звонков с обязательным шифрованием. SIP — классическая IP-телефония. RTSP управляет просмотром видеопотоков с IP-камер. RTMP служит для загрузки прямой трансляции от стримера (OBS) на платформу.",
    },
]

SECURITY_LABELS = {
    "encrypted": "Защищён / Шифрование",
    "optional": "Защита опциональна (TLS)",
    "plaintext": "Открытый текст",
    "infra": "Базовый / Сетевой",
}

RELATION_TYPE_LABELS = {
    "runs_over": "Работает поверх",
    "secures": "Защищает / шифрует",
    "uses": "Использует в работе",
    "compares": "Эволюция / альтернатива",
}


def build():
    existing = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    raw = existing["protocols"]
    domain_by_proto = {}
    for d in DOMAINS:
        for pid in d["protocols"]:
            domain_by_proto[pid] = d["id"]

    concepts_by_proto = {}
    for c in GLOSSARY:
        for pid in c["protocols"]:
            concepts_by_proto.setdefault(pid, []).append(c["id"])

    protocols = []
    for item in raw:
        pid = item["id"]
        meta = META_OVERRIDES[pid]
        protocols.append({
            "order": item["order"],
            "id": pid,
            "name": item["name"],
            "title": item["title"],
            "full": item["full"],
            "overviewFull": item["overviewFull"],
            "description": item["description"],
            "originalGroup": item["originalGroup"],
            "domain": domain_by_proto[pid],
            "layer": item["layer"],
            "ports": meta["ports"],
            "transport": meta["transport"],
            "security": meta["security"],
            "rfc": meta["rfc"],
            "facts": item["facts"],
            "nodes": item["nodes"],
            "steps": item["steps"],
            "concepts": concepts_by_proto.get(pid, []),
        })

    # Verify all 39 protocols are mapped and all relations reference valid IDs
    valid_ids = {p["id"] for p in protocols}
    assert len(valid_ids) == 39, f"Expected 39 protocols, got {len(valid_ids)}"
    for rel in RELATIONS:
        assert rel["from"] in valid_ids and rel["to"] in valid_ids, f"Invalid relation: {rel}"

    # Verify no orphan nodes in the relationship graph
    connected = set()
    for rel in RELATIONS:
        connected.add(rel["from"])
        connected.add(rel["to"])
    orphans = valid_ids - connected
    assert not orphans, f"Orphan protocols without relations: {orphans}"

    dataset = {
        "meta": {
            "title": "Атлас сетевых протоколов",
            "sourceUrl": "https://protocol-explorer-alpha.vercel.app/",
            "sourceAuthor": "Dilum Sanjaya (Protocol Explorer)",
            "protocolCount": len(protocols),
            "domainCount": len(DOMAINS),
            "stepCount": sum(len(p["steps"]) for p in protocols),
            "packetCount": sum(len(s["packets"]) for p in protocols for s in p["steps"]),
            "relationCount": len(RELATIONS),
            "glossaryCount": len(GLOSSARY),
        },
        "domains": DOMAINS,
        "osiLayers": OSI_LAYERS,
        "protocols": protocols,
        "relations": RELATIONS,
        "glossary": GLOSSARY,
        "learningPaths": LEARNING_PATHS,
        "comparisons": COMPARISONS,
    }

    # 1. Write data/protocols.json
    (ROOT / "data").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "protocols.json").write_text(
        json.dumps(dataset, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. Write assets/data.js (works under file:// AND GitHub Pages!)
    (ROOT / "assets").mkdir(parents=True, exist_ok=True)
    js_payload = "// Автоматически сгенерировано scripts/build_knowledge_base.py\nwindow.PROTOCOL_ATLAS_DATA = " + json.dumps(dataset, ensure_ascii=False) + ";\n"
    (ROOT / "assets" / "data.js").write_text(js_payload, encoding="utf-8")

    # 3. Generate Markdown knowledge-base/
    generate_markdown_kb(dataset)
    print(f"OK: {len(protocols)} protocols, {len(RELATIONS)} relations, {dataset['meta']['stepCount']} steps, {dataset['meta']['packetCount']} packets.")


def generate_markdown_kb(dataset):
    kb = ROOT / "knowledge-base"
    kb.mkdir(parents=True, exist_ok=True)

    proto_map = {p["id"]: p for p in dataset["protocols"]}
    domain_map = {d["id"]: d for d in dataset["domains"]}
    osi_map = {l["layer"]: l for l in dataset["osiLayers"]}

    # Helper to compute relative path to a protocol md file from kb root
    def proto_rel_path(pid):
        d = domain_map[proto_map[pid]["domain"]]
        return f"{d['folder']}/{pid}.md"

    # Per-domain folders & protocol files
    for d in dataset["domains"]:
        dfolder = kb / d["folder"]
        dfolder.mkdir(parents=True, exist_ok=True)

        # Domain README
        lines = [
            f"# {d['order']:02d}. {d['name']}",
            "",
            f"> {d['description']}",
            "",
            "## Протоколы раздела",
            "",
            "| Протокол | Уровень OSI | Порты | Транспорт | Безопасность | Кратко |",
            "| :--- | :---: | :--- | :--- | :--- | :--- |",
        ]
        for pid in d["protocols"]:
            p = proto_map[pid]
            lines.append(
                f"| [{p['name']}](./{pid}.md) | L{p['layer']} ({osi_map[p['layer']]['name']}) | `{p['ports']}` | {p['transport']} | {SECURITY_LABELS[p['security']]} | {p['title']} |"
            )
        lines.append("")
        lines.append("[← Вернуться к карте базы знаний](../README.md)")
        (dfolder / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

        # Individual protocol notes
        for pid in d["protocols"]:
            p = proto_map[pid]
            osi = osi_map[p["layer"]]
            outgoing = [r for r in dataset["relations"] if r["from"] == pid]
            incoming = [r for r in dataset["relations"] if r["to"] == pid]

            md = [
                f"# {p['name']} — {p['title']}",
                "",
                f"**Полное название:** {p['full']}  ",
                f"**Тематический раздел:** [{d['name']}](./README.md)  ",
                f"**Уровень модели OSI:** Уровень {p['layer']} — {osi['name']} (`{osi['enName']}`)  ",
                f"**Порты / идентификатор:** `{p['ports']}` · **Транспорт:** {p['transport']} · **Статус защиты:** {SECURITY_LABELS[p['security']]}  ",
                f"**Спецификация:** `{p['rfc']}`",
                "",
                "## Обзор",
                "",
                p["description"],
                "",
                "## Ключевые характеристики",
                "",
                "| Параметр | Значение |",
                "| :--- | :--- |",
            ]
            for k, v in p["facts"]:
                md.append(f"| **{k}** | {v} |")

            md.extend([
                "",
                "## Участники обмена",
                "",
                " → ".join(f"`{n['label']}`" for n in p["nodes"]),
                "",
                f"## Пошаговый разбор ({len(p['steps'])} шагов)",
                "",
            ])
            for st in p["steps"]:
                md.append(f"### Шаг {st['index']}. {st['title']}")
                if st["desc"]:
                    md.append(f"*{st['desc']}*")
                md.append("")
                if st["detail"]:
                    md.append(st["detail"])
                    md.append("")
                if st["facts"]:
                    for fk, fv in st["facts"]:
                        md.append(f"- **{fk}:** {fv}")
                    md.append("")
                if st["packets"]:
                    md.append("**Ключевые пакеты этапа:**")
                    md.append("")
                    for pk in st["packets"]:
                        md.append(f"- `{pk['from']} → {pk['to']}` · **{pk['label']}** (`{pk['proto']}`, {pk['len']}): {pk['info']}")
                    md.append("")

            md.extend(["## Взаимосвязи с другими протоколами", ""])
            if outgoing:
                md.append("### На что опирается и с чем связан")
                md.append("")
                for r in outgoing:
                    target = proto_map[r["to"]]
                    md.append(f"- **{RELATION_TYPE_LABELS[r['type']]}** → [{target['name']}](../{proto_rel_path(r['to'])}): {r['label']}")
                md.append("")
            if incoming:
                md.append("### Какие протоколы используют или дополняют его")
                md.append("")
                for r in incoming:
                    src = proto_map[r["from"]]
                    md.append(f"- [{src['name']}](../{proto_rel_path(r['from'])}) (**{RELATION_TYPE_LABELS[r['type']]}**): {r['label']}")
                md.append("")

            if p["concepts"]:
                gloss_map = {g["id"]: g for g in dataset["glossary"]}
                md.append("## Связанные понятия")
                md.append("")
                md.append(" · ".join(f"[{gloss_map[cid]['term']}](../glossary.md#{cid})" for cid in p["concepts"]))
                md.append("")

            md.append(f"[← К разделу «{d['name']}»](./README.md) · [Карта базы знаний](../README.md)")
            (dfolder / f"{pid}.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # knowledge-base/README.md
    kb_readme = [
        "# База знаний: Атлас сетевых протоколов",
        "",
        "Систематизированная база знаний по материалам интерактивного курса [Protocol Explorer](https://protocol-explorer-alpha.vercel.app/). Охватывает **39 сетевых протоколов**, объединённых в **8 тематических разделов**, распределённых по **7 уровням модели OSI** и связанных графом из **82 семантических связей**.",
        "",
        "## Навигация по справочным материалам",
        "",
        "- [Модель OSI и распределение протоколов по уровням](./osi-model.md)",
        "- [Карта взаимосвязей и Mermaid-схемы стека](./relationships.md)",
        "- [Глоссарий ключевых сетевых понятий](./glossary.md)",
        "- [Рекомендуемые маршруты изучения](./learning-paths.md)",
        "",
        "## Тематические разделы",
        "",
    ]
    for d in dataset["domains"]:
        plist = ", ".join(f"[{proto_map[pid]['name']}](./{d['folder']}/{pid}.md)" for pid in d["protocols"])
        kb_readme.append(f"### {d['order']:02d}. [{d['name']}](./{d['folder']}/README.md)")
        kb_readme.append("")
        kb_readme.append(d["description"])
        kb_readme.append("")
        kb_readme.append(f"**Протоколы ({len(d['protocols'])}):** {plist}")
        kb_readme.append("")
    (kb / "README.md").write_text("\n".join(kb_readme) + "\n", encoding="utf-8")

    # knowledge-base/osi-model.md
    osi_md = [
        "# Модель OSI: распределение 39 протоколов по уровням",
        "",
        "Сетевой стек организован слоями: каждый уровень решает свою задачу и инкапсулирует данные верхнего уровня внутрь собственных заголовков.",
        "",
    ]
    for layer in dataset["osiLayers"]:
        lprotos = [p for p in dataset["protocols"] if p["layer"] == layer["layer"]]
        osi_md.append(f"## Уровень {layer['layer']} — {layer['name']} ({layer['enName']})")
        osi_md.append("")
        osi_md.append(f"**Единица данных (PDU):** `{layer['pdu']}`  ")
        osi_md.append(f"{layer['role']}")
        osi_md.append("")
        if lprotos:
            osi_md.append("| Протокол | Раздел | Порты / Идентификатор | Суть |")
            osi_md.append("| :--- | :--- | :--- | :--- |")
            for p in lprotos:
                osi_md.append(f"| [{p['name']}](./{proto_rel_path(p['id'])}) | {domain_map[p['domain']]['shortName']} | `{p['ports']}` | {p['title']} |")
            osi_md.append("")
        else:
            osi_md.append("*На физическом уровне передаются электрические, оптические и радиосигналы, служащие средой для протоколов уровня 2 (Ethernet, Wi-Fi).*")
            osi_md.append("")
    (kb / "osi-model.md").write_text("\n".join(osi_md) + "\n", encoding="utf-8")

    # knowledge-base/relationships.md
    rel_md = [
        "# Взаимосвязи сетевых протоколов",
        "",
        "Протоколы в интернете не существуют изолированно: прикладные сервисы опираются на транспорт, транспорт — на IP, IP — на канальный уровень, а протоколы безопасности и прокси встраиваются между слоями.",
        "",
        "## Ключевая архитектура веб-стека и туннелей",
        "",
        "```mermaid",
        "flowchart BT",
        '  eth["Ethernet (L2)"]',
        '  wifi["Wi-Fi WPA2 (L2)"]',
        '  wpa3["WPA3 SAE"] -.->|усиливает| wifi',
        '  rad["RADIUS 802.1X"] -.->|Enterprise| wifi',
        '  pppoe["PPPoE (L2)"] --> eth',
        '  ip["IPv4 (L3)"] --> eth',
        '  ip --> wifi',
        '  ip --> pppoe',
        '  ipv6["IPv6 (L3)"] --> eth',
        '  wg["WireGuard VPN"] --> udp["UDP (L4)"]',
        '  ipsec["IPsec IKEv2/ESP"] -.->|шифрует| ip',
        '  tcp["TCP (L4)"] --> ip',
        '  udp --> ip',
        '  quic["QUIC / HTTP3 (L4)"] --> udp',
        '  tls["TLS/SSL (L6)"] --> tcp',
        '  http["HTTP (L7)"] --> tcp',
        '  https["HTTPS (L7)"] --> tls',
        '  ws["WebSocket"] --> http',
        '  dns["DNS (L7)"] --> udp',
        '  doh["DNS over HTTPS"] --> https',
        '  dnssec["DNSSEC"] -.->|подписывает| dns',
        "```",
        "",
        "## Полный реестр связей",
        "",
        "| От протокола | Тип связи | К протоколу | Пояснение |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for r in dataset["relations"]:
        pf = proto_map[r["from"]]
        pt = proto_map[r["to"]]
        rel_md.append(f"| [{pf['name']}](./{proto_rel_path(pf['id'])}) | {RELATION_TYPE_LABELS[r['type']]} | [{pt['name']}](./{proto_rel_path(pt['id'])}) | {r['label']} |")
    (kb / "relationships.md").write_text("\n".join(rel_md) + "\n", encoding="utf-8")

    # knowledge-base/glossary.md
    gl_md = [
        "# Глоссарий ключевых сетевых понятий",
        "",
        "Сквозные концепции, которые повторяются в разных протоколах курса Protocol Explorer.",
        "",
    ]
    for g in dataset["glossary"]:
        links = ", ".join(f"[{proto_map[pid]['name']}](./{proto_rel_path(pid)})" for pid in g["protocols"])
        gl_md.append(f"## <a id=\"{g['id']}\"></a>{g['term']}")
        gl_md.append(f"*Категория: {g['category']}*")
        gl_md.append("")
        gl_md.append(g["summary"])
        gl_md.append("")
        gl_md.append(f"**Встречается в протоколах:** {links}")
        gl_md.append("")
    (kb / "glossary.md").write_text("\n".join(gl_md) + "\n", encoding="utf-8")

    # knowledge-base/learning-paths.md
    lp_md = [
        "# Маршруты изучения сетевых протоколов",
        "",
        "Четыре логических маршрута для последовательного освоения всех 39 протоколов.",
        "",
    ]
    for idx, lp in enumerate(dataset["learningPaths"], 1):
        lp_md.append(f"## {idx}. {lp['title']}")
        lp_md.append(f"*{lp['level']} · {lp['subtitle']}*")
        lp_md.append("")
        for s_idx, pid in enumerate(lp["steps"], 1):
            p = proto_map[pid]
            lp_md.append(f"{s_idx}. [{p['name']}](./{proto_rel_path(pid)}) — {p['title']} (L{p['layer']}, `{p['ports']}`)")
        lp_md.append("")
    (kb / "learning-paths.md").write_text("\n".join(lp_md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
