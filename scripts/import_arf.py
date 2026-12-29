#!/usr/bin/env python3
"""Import OSINT Framework arf.json; localizes categories, not individual descriptions."""
import argparse,hashlib,json,urllib.request
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEFAULT_URL="https://raw.githubusercontent.com/lockfale/OSINT-Framework/master/public/arf.json"
CATEGORY_RU={
  "Search": "Поиск",
  "Analytics": "Аналитика",
  "Reputation": "Репутация",
  "Discovery": "Обнаружение",
  "Academic / Publication Search": "Поиск научных публикаций",
  "Subdomains": "Поддомены",
  "Court / Criminal Records": "Судебные и уголовные записи",
  "Whois Records": "Записи WHOIS",
  "OSINT Automation": "Автоматизация OSINT",
  "Metadata": "Метаданные",
  "General People Search": "Общий поиск людей",
  "General Search": "Общий поиск",
  "Company Profiles": "Профили компаний",
  "Web": "Веб",
  "Hosted Automated Analysis": "Автоматизированный анализ в облаке",
  "Email Search": "Поиск электронной почты",
  "Domain Blacklists": "Чёрные списки доменов",
  "Host / Port Discovery": "Обнаружение узлов и портов",
  "News Search": "Поиск новостей",
  "Other Social Networks": "Другие социальные сети",
  "Privacy / Clean Up": "Приватность и очистка цифрового следа",
  "Text": "Текст",
  "AI Detectors": "Детекторы ИИ",
  "Email Verification": "Проверка электронной почты",
  "Search Tools": "Инструменты поиска",
  "VPN Tests": "Проверка VPN",
  "Vehicle Records": "Записи о транспортных средствах",
  "Chain Analysis Platforms": "Платформы анализа блокчейна",
  "Web Browsing": "Веб-сёрфинг",
  "Certificate Search": "Поиск сертификатов",
  "Geolocation": "Геолокация",
  "IPv4": "IPv4-адреса",
  "Deepfake Detection": "Обнаружение дипфейков",
  "Virtual Machines": "Виртуальные машины",
  "Specific Sites": "Отдельные сайты",
  "Change Detection": "Отслеживание изменений",
  "Instagram": "Instagram",
  "Bitcoin": "Биткоин",
  "Analyze / Record": "Анализ и запись",
  "Common GoogleDorks": "Популярные Google Dorks",
  "WeChat / LINE": "WeChat / LINE",
  "General Info & News": "Общие сведения и новости",
  "Air Traffic Records": "Данные авиасообщения",
  "Marine Records": "Данные морского транспорта",
  "Code Search": "Поиск кода",
  "Pictures": "Изображения",
  "Fact-checking Tools": "Инструменты фактчекинга",
  "Javascript": "JavaScript",
  "Anonymous Browsing": "Анонимный просмотр",
  "URL Expanders": "Раскрытие коротких URL",
  "Azure/GCP Discovery": "Обнаружение ресурсов Azure/GCP",
  "Email Address Search": "Поиск адресов электронной почты",
  "Reverse Image Search": "Обратный поиск изображений",
  "Image Analysis": "Анализ изображений",
  "Video Analysis": "Анализ видео",
  "Document Analysis": "Анализ документов",
  "Username Search Engines": "Поисковые системы по никам",
  "Username Checkers": "Проверка имени пользователя",
  "People Search Engines": "Поиск людей",
  "Phone Number Search": "Поиск по номеру телефона",
  "Social Media": "Социальные сети",
  "Public Records Search": "Поиск в публичных реестрах",
  "Domain Search": "Поиск доменов",
  "DNS Records": "DNS-записи",
  "IP Address Search": "Поиск IP-адресов",
  "Threat Intelligence": "Разведка киберугроз",
  "Malware Analysis": "Анализ вредоносного ПО",
  "File Analysis": "Анализ файлов",
  "Archives": "Архивы",
  "Maps": "Карты",
  "Location Search": "Поиск местоположений",
  "Company Search": "Поиск компаний",
  "Financial Records": "Финансовые записи",
  "Cryptocurrency": "Криптовалюты",
  "Training": "Обучение",
  "Documentation": "Документация",
  "Evidence Capture": "Фиксация доказательств",
  "Translation": "Перевод",
  "Messaging": "Обмен сообщениями",
  "Forums": "Форумы",
  "Blogs": "Блоги",
  "Search Engines": "Поисковые системы",
  "Social Networks": "Социальные сети",
  "Dark Web": "Даркнет",
  "Cloud Infrastructure": "Облачная инфраструктура",
  "IP & MAC Address": "IP- и MAC-адреса",
  "Images / Videos / Docs": "Изображения, видео и документы",
  "Username": "Поиск по имени пользователя",
  "Email Address": "Электронная почта",
  "Domain Name": "Домены",
  "Public Records": "Публичные реестры",
  "Business Records": "Данные о компаниях",
  "Geolocation Tools / Maps": "Геолокация и карты",
  "Language Translation": "Перевод языков",
  "Instant Messaging": "Мессенджеры",
  "Telephone Numbers": "Телефонные номера",
  "Compliance & Risk Intelligence": "Комплаенс и оценка рисков",
  "Transportation": "Транспорт",
  "Online Communities": "Онлайн-сообщества",
  "Mobile OSINT": "Мобильный OSINT",
  "Disinformation & Media Verification": "Проверка информации и медиа",
  "Blockchain & Cryptocurrency": "Блокчейн и криптовалюты",
  "Classifieds": "Доски объявлений",
  "Encoding / Decoding": "Кодирование и декодирование",
  "Tools": "Инструменты",
  "AI Tools": "Инструменты ИИ",
  "Malicious File Analysis": "Анализ вредоносных файлов",
  "OpSec": "Операционная безопасность (OPSEC)",
  "Documentation / Evidence Capture": "Документирование и фиксация доказательств",
  "AWS Enumeration": "Перечисление ресурсов AWS",
  "Additional Resources": "Дополнительные ресурсы",
  "Analysis": "Анализ",
  "Android": "Android",
  "Annual Reports": "Годовые отчёты",
  "Anonymous VPNs": "Анонимные VPN",
  "App Analysis": "Анализ приложений",
  "Apps": "Приложения",
  "Archive / Deleted Tweets": "Архивы и удалённые твиты",
  "BGP": "BGP",
  "Barcodes / QR": "Штрихкоды и QR-коды",
  "Beneficial Ownership Lookup": "Поиск конечных бенефициаров",
  "Birth Records": "Записи о рождении",
  "Blacklists": "Чёрные списки",
  "Blog Search Engines": "Поисковые системы по блогам",
  "Bluesky": "Bluesky",
  "Breach Data": "Данные об утечках",
  "Browser Tests": "Тесты браузера",
  "Chat Archive Analysis": "Анализ архивов чатов",
  "Clients": "Клиенты",
  "Cloud Configuration Analysis": "Анализ конфигурации облака",
  "Common Email Formats": "Типовые форматы адресов электронной почты",
  "Coordinates": "Координаты",
  "DNSSEC": "DNSSEC",
  "Data Leaks": "Утечки данных",
  "Dating": "Знакомства",
  "DeFi & DEX Tracing": "Отслеживание DeFi и DEX",
  "Death Records": "Записи о смерти",
  "Device Forensics": "Компьютерно-техническая экспертиза устройств",
  "Disclosure Sites": "Сайты публикации раскрытых данных",
  "Discord": "Discord",
  "Discord Servers": "Серверы Discord",
  "Documents": "Документы",
  "Employee Profiles & Resumes": "Профили сотрудников и резюме",
  "Emulation Tools": "Инструменты эмуляции",
  "Ethereum": "Ethereum",
  "FTP Search": "Поиск FTP",
  "Facebook": "Facebook",
  "Fediverse/Mastodon": "Fediverse / Mastodon",
  "Financial / Tax Resources": "Финансовые и налоговые ресурсы",
  "Flickr": "Flickr",
  "Fonts": "Шрифты",
  "Forensics": "Компьютерная криминалистика",
  "Forum Search Engines": "Поисковые системы по форумам",
  "Games": "Игры",
  "General Info": "Общие сведения",
  "Geolocation Tools": "Инструменты геолокации",
  "Government Records": "Государственные записи",
  "Graph Visualization": "Визуализация графов",
  "Hashtag": "Хештеги",
  "IP Loggers": "Регистраторы IP-адресов",
  "IPv6": "IPv6-адреса",
  "IRC Search": "Поиск IRC",
  "Images": "Изображения",
  "International": "Международные ресурсы",
  "KYC / AML Tools": "Инструменты KYC / AML",
  "LLM Enabled Tools": "Инструменты с поддержкой больших языковых моделей",
  "LLMs": "Большие языковые модели",
  "LinkedIn": "LinkedIn",
  "Location / Mapping": "Местоположение и картография",
  "Mail Blacklists": "Почтовые чёрные списки",
  "Map Locations": "Места на карте",
  "Map Reporting Tools": "Инструменты сообщений о местах на карте",
  "Meta Search": "Метапоиск",
  "Metadata / Style": "Метаданные и стиль",
  "Mixer Tracking": "Отслеживание криптомиксеров",
  "Mobile Coverage": "Покрытие мобильной связи",
  "Monero": "Monero",
  "Multi-Chain Explorers": "Обозреватели нескольких блокчейнов",
  "NFT Provenance": "Происхождение NFT",
  "Neighbor Domains": "Соседние домены",
  "Network Analysis Tools": "Инструменты сетевого анализа",
  "OCR": "Распознавание текста (OCR)",
  "Office Files": "Файлы Office",
  "Other Media": "Другие медиа",
  "Other Search": "Другие инструменты поиска",
  "PCAPs": "Файлы PCAP",
  "PDFs": "PDF-документы",
  "PHP": "PHP",
  "PassiveDNS": "Пассивный DNS",
  "Paste Sites": "Сайты публикации фрагментов текста",
  "Patent Records": "Патентные записи",
  "Pentesting Recon": "Разведка для тестирования на проникновение",
  "Persona Creation": "Создание цифрового образа",
  "Privacy Coin Analysis": "Анализ приватных криптовалют",
  "Profile": "Профиль",
  "Property Records": "Записи о недвижимости",
  "Protected by Cloud Services": "Защищённые облачными сервисами",
  "Proxy Tests": "Проверка прокси",
  "Public Datasets": "Открытые наборы данных",
  "Python": "Python",
  "Railway Records": "Данные о железнодорожном транспорте",
  "Reddit": "Reddit",
  "Reddit Communities": "Сообщества Reddit",
  "Registries": "Реестры",
  "Report Malicious Sites": "Сообщение о вредоносных сайтах",
  "Resources": "Ресурсы",
  "Reverse Media Search": "Обратный поиск медиа",
  "S3/Blob Storage": "Хранилища S3 / Blob",
  "SaaS Footprinting": "Исследование цифрового следа SaaS",
  "Sanctions / PEP": "Санкции и политически значимые лица (PEP)",
  "Sanctions Screening": "Проверка по санкционным спискам",
  "Scanners": "Сканеры",
  "Screen Capture": "Захват экрана",
  "Search Engine Guides": "Руководства по поисковым системам",
  "Signal / Phone Lookup": "Поиск Signal и телефонных данных",
  "Slack": "Slack",
  "Social Analysis": "Анализ социальных связей",
  "Social Networking": "Социальные сети",
  "Source Verification": "Проверка источников",
  "Spoof User-Agent": "Подмена User-Agent",
  "Steam, Discord & Gaming Networks": "Steam, Discord и игровые сети",
  "Streaming Video": "Потоковое видео",
  "TOR": "Tor",
  "TOR Directories": "Каталоги Tor",
  "TOR Search": "Поиск в Tor",
  "Telegram": "Telegram",
  "Threads": "Threads",
  "TikTok": "TikTok",
  "Twitter": "Twitter / X",
  "Typosquatting": "Тайпсквоттинг (похожие домены)",
  "US County Data": "Данные округов США",
  "US Political Records": "Политические данные США",
  "US Voter Records": "Записи избирателей США",
  "Unix": "Unix",
  "Videos": "Видео",
  "Voicemail": "Голосовая почта",
  "Vulnerabilities": "Уязвимости",
  "Wallet Clustering & Address Analysis": "Кластеризация кошельков и анализ адресов",
  "Webcams": "Веб-камеры",
  "WhatsApp": "WhatsApp",
  "Windows": "Windows",
  "Wireless Network Info": "Сведения о беспроводных сетях",
  "Wordlist": "Списки слов",
  "XOR": "XOR",
  "iOS": "iOS"
}
CATEGORY_PURPOSE_RU={
  "Username": "Поиск публичных профилей и связанных аккаунтов по никнейму.",
  "Email Address": "Поиск публичных упоминаний адреса, проверка домена почты и исследование цифровых следов.",
  "Domain Name": "Исследование доменов, DNS-записей, поддоменов и связанной веб-инфраструктуры.",
  "Cloud Infrastructure": "Поиск публичных сведений об облачных ресурсах и их конфигурации.",
  "IP & MAC Address": "Исследование сетевых адресов и связанных публичных технических сведений.",
  "Images / Videos / Docs": "Поиск, извлечение метаданных и проверка происхождения мультимедийных материалов.",
  "Social Networks": "Поиск открытых публикаций, профилей и связей в социальных платформах.",
  "Instant Messaging": "Исследование публичных каналов, групп и открытых данных мессенджеров.",
  "People Search Engines": "Поиск публичных записей и упоминаний, связанных с человеком.",
  "Dating": "Исследование открытых профилей и публичных сведений сервисов знакомств.",
  "Telephone Numbers": "Поиск публичных упоминаний и сведений, связанных с номером.",
  "Public Records": "Поиск сведений в открытых государственных и общественных реестрах.",
  "Compliance & Risk Intelligence": "Проверка публичных корпоративных сведений, санкционных списков и индикаторов риска.",
  "Business Records": "Поиск регистрационных, финансовых и иных открытых сведений о компаниях.",
  "Transportation": "Исследование открытых данных о транспорте, перевозках и перемещениях.",
  "Geolocation Tools / Maps": "Сопоставление мест, координат, карт и визуальных ориентиров.",
  "Search Engines": "Поиск публичной информации в вебе и специализированных индексах.",
  "Online Communities": "Поиск открытых обсуждений, публикаций и материалов сообществ.",
  "Archives": "Поиск сохранённых копий страниц и исторических версий веб-ресурсов.",
  "Language Translation": "Перевод и первичная обработка материалов на разных языках.",
  "Mobile OSINT": "Исследование открытых данных, связанных с мобильными устройствами и приложениями.",
  "Dark Web": "Исследование доступных открытых источников в сетях и сервисах даркнета; соблюдайте закон.",
  "Disinformation & Media Verification": "Проверка контекста, подлинности и распространения изображений, видео и заявлений.",
  "Blockchain & Cryptocurrency": "Исследование публичных транзакций и адресов в блокчейн-сетях.",
  "Classifieds": "Поиск открытых объявлений и сопоставление опубликованных предложений.",
  "Encoding / Decoding": "Преобразование кодировок, строк и распространённых форматов данных.",
  "Tools": "Вспомогательные инструменты для сбора, обработки и анализа открытых данных.",
  "AI Tools": "Использование ИИ для поиска, суммаризации и обработки открытых материалов.",
  "Malicious File Analysis": "Безопасный анализ подозрительных файлов и технических индикаторов.",
  "OpSec": "Оценка цифрового следа и снижение случайного раскрытия собственных данных.",
  "Documentation / Evidence Capture": "Сохранение страниц, метаданных и материалов с фиксацией источника и времени.",
  "Training": "Учебные материалы и практические упражнения по OSINT."
}
def stable_id(url,categories,name,index):
    basis=(url.strip().lower()+"|"+"/".join(categories)+"|"+name).lower()
    a=0x811c9dc5; b=0x9e3779b9
    for ch in basis:
        a=((a^ord(ch))*0x01000193)&0xffffffff
        b=((b^ord(ch))*0x85ebca6b)&0xffffffff
    slug="".join(ch.lower() if ch.isalnum() else "-" for ch in name).strip("-")
    slug="-".join(part for part in slug.split("-") if part)[:42] or "tool"
    return slug+"-"+format(a,"08x")+format(b,"08x")+"-"+str(index)
def flatten(node,categories,result,source_url):
    name=str(node.get("name") or "").strip(); kind=node.get("type")
    if kind=="folder":
        next_categories=categories+([name] if name and name!="OSINT Framework" else [])
        for child in node.get("children",[]) or []:
            if isinstance(child,dict): flatten(child,next_categories,result,source_url)
        return
    if kind!="url" or not node.get("url"): return
    url=str(node["url"]).strip()
    if not url.startswith(("https://","http://")): return
    path_ru=[CATEGORY_RU.get(item,item) for item in categories]
    category_en=categories[-1] if categories else "Uncategorized"; category_ru=path_ru[-1] if path_ru else "Без категории"
    purpose_ru=CATEGORY_PURPOSE_RU.get(categories[0] if categories else "",f"Инструмент из раздела «{category_ru}». Уточните возможности на сайте разработчика.")
    markers=[]
    if node.get("localInstall"): markers.append("T")
    if node.get("googleDork"): markers.append("D")
    if node.get("registration"): markers.append("R")
    if node.get("editUrl"): markers.append("M")
    result.append({"id":stable_id(url,categories,name,len(result)+1),"nameRu":name,"nameEn":name,"category":category_ru,"categoryRu":category_ru,"categoryEn":category_en,"categoryPath":categories,"categoryPathRu":path_ru,"description":str(node.get("description") or ""),"descriptionRu":purpose_ru,"purpose":str(node.get("bestFor") or ""),"purposeRu":purpose_ru,"bestFor":str(node.get("bestFor") or ""),"input":str(node.get("input") or ""),"output":str(node.get("output") or ""),"type":"web","url":url,"registration":bool(node.get("registration")),"install":bool(node.get("localInstall")),"localInstall":bool(node.get("localInstall")),"googleDork":bool(node.get("googleDork")),"editUrl":bool(node.get("editUrl")),"markers":markers,"pricing":str(node.get("pricing") or "unknown"),"opsec":str(node.get("opsec") or "unknown"),"opsecNote":str(node.get("opsecNote") or ""),"status":str(node.get("status") or "unconfirmed"),"deprecated":bool(node.get("deprecated")),"checked":"","source":"upstream","sourceUrl":source_url,"importedOn":date.today().isoformat()})
def validate_snapshot(source):
    """Reject malformed source structure before flattening can silently skip data."""
    if not isinstance(source, dict):
        raise ValueError("snapshot root must be a JSON object")
    if source.get("type") != "folder":
        raise ValueError("snapshot root must have type 'folder'")
    if not isinstance(source.get("children"), list):
        raise ValueError("snapshot root must contain a children array")
    def walk(node, path="$"):
        if not isinstance(node, dict):
            raise ValueError(f"{path} must be an object")
        kind = node.get("type")
        if kind == "folder":
            children = node.get("children")
            if not isinstance(children, list):
                raise ValueError(f"{path}.children must be an array")
            for index, child in enumerate(children):
                walk(child, f"{path}.children[{index}]")
        elif kind == "url":
            if not isinstance(node.get("url"), str) or not node["url"].strip():
                raise ValueError(f"{path}.url must be a non-empty string")
        # Unknown node types are preserved as ignored upstream extensions.
    walk(source)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",default=DEFAULT_URL,help="upstream JSON URL (used only when --input is omitted)")
    parser.add_argument("--input",help="read a previously saved upstream JSON snapshot; no network request is made")
    parser.add_argument("--output",default="data/tools.generated.json")
    args=parser.parse_args()
    if args.input:
        input_path=Path(args.input)
        if not input_path.is_absolute(): input_path=ROOT/input_path
        try:
            raw_snapshot = input_path.read_bytes()
            source = json.loads(raw_snapshot.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Cannot read input snapshot: {exc}")
        source_url=args.url
    else:
        req=urllib.request.Request(args.url,headers={"User-Agent":"osint-catalog-ru-importer/1.1"})
        try:
            with urllib.request.urlopen(req,timeout=45) as response:
                raw_snapshot = response.read()
            source = json.loads(raw_snapshot.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Cannot fetch/parse upstream snapshot: {exc}")
        source_url=args.url
    try:
        validate_snapshot(source)
    except ValueError as exc:
        raise SystemExit(f"Invalid source snapshot: {exc}")
    snapshot_sha256 = hashlib.sha256(raw_snapshot).hexdigest()
    records=[]; flatten(source,[],records,source_url)
    if len(records)<500: raise SystemExit(f"Only {len(records)} records found; refusing unexpectedly small import.")
    ids=[r["id"] for r in records]
    if len(ids)!=len(set(ids)): raise SystemExit("Generated duplicate IDs; refusing to write output.")
    output=Path(args.output); output=output if output.is_absolute() else ROOT/output; output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({"metadata":{"source":"OSINT Framework","sourceUrl":source_url,"sourceSnapshotSha256":snapshot_sha256,"importedOn":date.today().isoformat(),"count":len(records),"duplicateUrls":len(records)-len(set(r["url"] for r in records)),"translationStatus":"Russian category explanations generated; individual source descriptions retained in English"},"tools":records},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Imported {len(records)} URL records; {len(set(r['url'] for r in records))} unique URLs.")
    print(f"Source snapshot SHA-256: {snapshot_sha256}")
    print("Russian category explanations added; individual upstream descriptions remain English. URL syntax/availability was not checked by this importer.")
    if args.input: print("Input mode: local snapshot; no network requests were made.")
if __name__=="__main__": main()
