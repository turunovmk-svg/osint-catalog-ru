#!/usr/bin/env python3
import json,re,sys
from pathlib import Path
from urllib.parse import urlparse
DATA_FILE=Path(__file__).resolve().parents[1]/"data"/"tools.json"
REQUIRED=("id","nameRu","nameEn","category","description","purpose","type","url","registration","install","checked")
ID_RE=re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$")
def fail(message): print("ERROR: "+message,file=sys.stderr); raise SystemExit(1)
def main():
 try: data=json.loads(DATA_FILE.read_text(encoding="utf-8"))
 except (OSError,json.JSONDecodeError) as exc: fail("cannot read valid JSON: "+str(exc))
 if not isinstance(data,dict) or not isinstance(data.get("tools"),list): fail("root JSON object must contain tools array")
 tools=data["tools"]
 if not tools: fail("catalog must not be empty")
 ids=set()
 for i,t in enumerate(tools,1):
  if not isinstance(t,dict): fail(f"tools[{i}] must be an object")
  missing=[k for k in REQUIRED if k not in t]
  if missing: fail(f"tools[{i}] missing fields: {missing}")
  ident=t["id"]
  if not isinstance(ident,str) or not ID_RE.fullmatch(ident): fail(f"tools[{i}] invalid id: {ident!r}")
  if ident in ids: fail("duplicate id: "+ident)
  ids.add(ident)
  if not isinstance(t["nameRu"],str) or not t["nameRu"].strip(): fail(ident+": nameRu empty")
  u=urlparse(str(t["url"]))
  if u.scheme not in ("http","https") or not u.netloc: fail(ident+": URL must be absolute HTTP(S)")
  if not isinstance(t["registration"],bool) or not isinstance(t["install"],bool): fail(ident+": registration/install must be booleans")
  if t.get("source")=="upstream" and (not t.get("categoryRu") or not isinstance(t.get("categoryPathRu"),list)): fail(ident+": missing localized category metadata")
 meta=data.get("metadata",{})
 if meta.get("source")=="OSINT Framework":
  specific_count=sum(bool(str(t.get("descriptionRuSpecific") or "").strip()) for t in tools)
  if meta.get("specificRussianDescriptionCount") != specific_count:
   fail("metadata.specificRussianDescriptionCount mismatch: expected "+str(specific_count)+", got "+repr(meta.get("specificRussianDescriptionCount")))
  if specific_count != len(tools):
   fail("every catalog record must have a Russian tool-specific explanation: "+str(specific_count)+"/"+str(len(tools)))
  for t in tools:
   specific=str(t.get("descriptionRuSpecific") or "").strip()
   if specific:
    if len(specific)<80: fail(t["id"]+": Russian tool-specific explanation is too short")
    if not re.search(r"[А-Яа-яЁё]",specific): fail(t["id"]+": tool-specific explanation must contain Russian text")
    generic=str(t.get("descriptionRu") or "").strip()
    if generic and specific==generic: fail(t["id"]+": tool-specific explanation duplicates generic category explanation")
  if len(tools)<500: fail("upstream catalog unexpectedly small")
  if meta.get("count")!=len(tools): fail("metadata.count mismatch")
  if not all(t.get("source")=="upstream" for t in tools): fail("non-upstream record in imported catalog")
  if meta.get("duplicateUrls") != len(tools)-len(set(t["url"] for t in tools)): fail("metadata.duplicateUrls mismatch")
  for t in tools:
   if not isinstance(t.get("categoryPathRu"),list) or not t["categoryPathRu"]: fail(t["id"]+": empty localized category path")
   if not isinstance(t.get("markers"),list): fail(t["id"]+": markers must be an array")
 print(f"Catalog validation passed: {len(ids)} records; unique IDs; required fields and HTTP(S) URLs valid.")
if __name__=="__main__": main()
