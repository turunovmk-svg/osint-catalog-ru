#!/usr/bin/env python3
"""Import OSINT Framework arf.json; localizes categories, not individual descriptions."""
import argparse,json,urllib.request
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
  "Documentation / Evidence Capture": "Документирование и фиксация доказательств"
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
def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--url",default=DEFAULT_URL); parser.add_argument("--output",default="data/tools.generated.json"); args=parser.parse_args()
    req=urllib.request.Request(args.url,headers={"User-Agent":"osint-catalog-ru-importer/1.1"})
    with urllib.request.urlopen(req,timeout=45) as response: source=json.load(response)
    records=[]; flatten(source,[],records,args.url)
    if len(records)<500: raise SystemExit(f"Only {len(records)} records found; refusing unexpectedly small import.")
    ids=[r["id"] for r in records]
    if len(ids)!=len(set(ids)): raise SystemExit("Generated duplicate IDs; refusing to write output.")
    output=Path(args.output); output=output if output.is_absolute() else ROOT/output; output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({"metadata":{"source":"OSINT Framework","sourceUrl":args.url,"importedOn":date.today().isoformat(),"count":len(records),"duplicateUrls":len(records)-len(set(r["url"] for r in records)),"translationStatus":"Russian category explanations generated; individual source descriptions retained in English"},"tools":records},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Imported {len(records)} URL records; {len(set(r['url'] for r in records))} unique URLs.")
    print("Russian category explanations added; individual upstream descriptions remain English. Links were not checked.")
if __name__=="__main__": main()
