"""Generic, allowlisted municipal festival PDF visual extraction.

Starts with Santa LucÃ­a, AgÃ¼imes and GÃ¡ldar official PDF programmes.
It reuses Telde's page renderer, Responses API JSON schema, two independent
visual readings, usage safeguards and evidence gate; there is no blind publish.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo
from collections import defaultdict

import requests
from pypdf import PdfReader
import telde_pdf_vision as vision
import telde_pdf_verified as gate
import telde_pdf_auto as telde
import telde_pdf_priority as priority
import municipal_pdf_sources as sources
import municipal_program_text as program_text

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/"data"/"municipal_pdf_pilot"
INDEX=ROOT/"public"/"municipal_pdf_programs.json"
REVIEW=WORK/"pending_review.json"
VERIFIED=WORK/"verified_events.json"
ARCHIVE=WORK/"expired_archive.json"
CACHE=WORK/"vision_cache.json"
STATE=WORK/"scan_state.json"
REPORT=WORK/"auto_report.json"
VERSION="text-fallback-vision-v3"  # cache format kept for existing verified records
COVERAGE_VERSION=2
MAX_DOCUMENT_BYTES=25_000_000
MONTH_RE=r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)"
DATE_RE=re.compile(r"(?<!\d)(\d{1,2})\s+(?:de\s+)?("+MONTH_RE+r")(?!\w)",re.I)
TIME_RE=re.compile(r"(?:[01]?\d|2[0-3])[:.][0-5]\d\s*(?:h\b)?",re.I)
def page_scores(pdf: PdfReader,year: int,today: dt.date,*,rollover=False):
    """Rank document pages with explicit future dates; never infer per-event dates."""
    page_info=[]
    for i,page in enumerate(pdf.pages):
        text=(page.extract_text() or "").strip()
        days=[]
        for match in DATE_RE.finditer(text):
            month=telde.MONTHS.get(telde.normalize(match.group(2)))
            try:
                when=dt.date(year+int(rollover and month==1),month,int(match.group(1)))
            except (ValueError,TypeError):
                continue
            if today<=when<=today+dt.timedelta(days=120):
                days.append(when)
        future=bool(days)
        times=len(TIME_RE.findall(text))
        # Pages with near-future explicit days and event hours first.
        score=3 if future and times else 2 if future else 1 if times else 0
        page_info.append((i,text,score,min(days) if days else None))
    return sorted(page_info,key=lambda e:(-e[2],e[3] or dt.date.max,e[0]))

def candidates(index,today,state):
    docs=[]
    for entry in index.get("programs",[]):
        m=entry.get("municipality")
        year=entry.get("year")
        url=entry.get("pdf_url")
        if m not in sources.SOURCES or type(year)!=int or not url:
            continue
        if not sources.verified_pdf(url,m,year):
            continue
        if not sources.active_program(entry,today) or sources.already_reviewed(url,today):
            continue
        # End hints are sourced from a reviewed cover of the exact official PDF.
        # Such programmes remain in inventory, but not in paid extraction.
        end=(priority.day_of(entry.get("program_end_hint"))
             if entry.get("program_end_evidence_url")==url else None)
        if end and end<today:
            continue
        age=priority.upload_age_months(url,today)
        if age is None:
            first_seen=priority.day_of(str(entry.get("first_seen_at",""))[:10])
            if not (end and end>=today) and not (first_seen and today-dt.timedelta(days=60)<=first_seen<=today):
                continue
            age=2
        if age < -1 or not (age<=3 or (end and end>=today)):
            continue
        ck=state.get(priority.doc_id(url),{})
        # Completed documents are not read again until their URL changes; the
        # periodically refreshed inventory can reveal the next year's PDF.
        checked=priority.day_of(ck.get("checked_at"))
        if (ck.get("coverage_version")==COVERAGE_VERSION and ck.get("scan_finished")
                and checked and today-checked<dt.timedelta(days=7)):
            continue
        if priority.pause_active(ck,today):
            continue
        future_hint=bool(end and end>=today)
        already_scanned=ck.get("scan_finished") or ck.get("complete")
        docs.append((2 if already_scanned else 0 if future_hint else 1,age,url,entry))
    docs.sort(key=lambda row:(row[0],row[1],row[2]))
    return [r[3] for r in docs]

def run(argv=None,*,today=None,session=None):
    ap=argparse.ArgumentParser()
    ap.add_argument("--api",action="store_true")
    ap.add_argument("--archive-only",action="store_true")
    ap.add_argument("--max-docs",type=int,default=1)
    ap.add_argument("--max-pages",type=int,default=3)
    ap.add_argument("--max-api-calls",type=int,default=4)
    ap.add_argument("--max-cost-usd",type=float,default=.05)
    args=ap.parse_args(argv)
    if not(1<=args.max_docs<=3 and 1<=args.max_pages<=5 and
           1<=args.max_api_calls<=8 and .02<=args.max_cost_usd<=.5):
        ap.error("Invalid PDF workload or budget limits")
    today=today or dt.datetime.now(ZoneInfo("Atlantic/Canary")).date()
    key=os.getenv("OPENAI_API_KEY","")
    api=bool(args.api and key)
    sess=session or requests.Session()
    index=vision.load_json(INDEX,{})
    state=vision.load_json(STATE,{})
    cache=vision.load_json(CACHE,{})
    pending={e["id"]:e for e in vision.load_json(REVIEW,[]) if isinstance(e,dict) and e.get("id")}
    verified={e["id"]:e for e in vision.load_json(VERIFIED,[]) if isinstance(e,dict) and e.get("id")}
    history={"|".join((e["id"],e.get("pdf_sha256",""),e.get("archived_from","pending_review"))):e
             for e in vision.load_json(ARCHIVE,[]) if isinstance(e,dict) and e.get("id")}
    archived=telda_archive(today,pending,verified,history)
    report={"checked_at":dt.datetime.now(dt.timezone.utc).isoformat(),
            "mode":"archive_only" if args.archive_only else "api" if api else "offline",
            "model":vision.MODEL,"api_calls":0,"usage_usd":0.,
            "documents":[],"errors":[],"deferred":[],"archived_this_run":archived}
    docs=[] if args.archive_only else candidates(index,today,state)
    for entry in docs:
        if len(report["documents"])>=args.max_docs:
            break
        url=entry["pdf_url"]
        municipality=entry["municipality"]
        year=entry["year"]
        rollover=sources.year_rollover(url,year)
        uid=priority.doc_id(url)
        try:
            robots=sources.robots_for(sess,sources.SOURCES[municipality]["host"])
            file,sha,size=vision.download_pdf(sess,url,robots,WORK/"pdf_cache",max_bytes=MAX_DOCUMENT_BYTES)
            pdf=PdfReader(str(file),strict=False)
            if not(1<=len(pdf.pages)<=vision.MAX_PAGE_COUNT):
                raise ValueError("Unexpected PDF page count")
            checkpoint=state.get(uid,{})
            if checkpoint.get("sha")!=sha:
                checkpoint={"sha":sha,"done_pages":[]}
                for c in (pending,verified):
                    for k,record in list(c.items()):
                        if record.get("pdf_url")==url and record.get("pdf_sha256")!=sha:
                            del c[k]
            done=set(checkpoint.get("done_pages",[]))
            if checkpoint.get("coverage_version")!=COVERAGE_VERSION:
                checkpoint["coverage_version"]=COVERAGE_VERSION
                checkpoint["read_pages"]=[]
                checkpoint["coverage_review"]={}
            read=set(checkpoint.get("read_pages",[]))
            gaps=checkpoint.setdefault("coverage_review",{})
            failures=checkpoint.setdefault("page_failures",{})
            pages=[e for e in page_scores(pdf,year,today,rollover=rollover) if e[0] not in read
                   and not (
                       (retry_date:=priority.day_of(
                           failures.get(str(e[0]),{}).get("retry_after")))
                       and retry_date>today)]
            report_doc={"municipality":municipality,"pdf_url":url,
                        "pdf_sha256":sha,"pages":len(pdf.pages),
                        "bytes":size,"inspected":[]}
            report["documents"].append(report_doc)
            for i,native,score,_ in pages[:args.max_pages]:
                info={"page":i+1,"native_text_chars":len(native),
                      "page_priority":score}
                report_doc["inspected"].append(info)
                first_key=f"{sha}/{i}/{vision.MODEL}/{VERSION}/ai_vision"
                second_key=f"{sha}/{i}/{vision.MODEL}/{VERSION}/independent_double_read"
                try:
                    native_items,native_info=program_text.parse(native,year,rollover=rollover)
                    info["native_coverage"]=native_info
                    if native_items and not native_info["ambiguous_lines"]:
                        native_records=[]
                        for item in native_items:
                            rec,err=vision.validate_candidate(item,year,entry["title"],url,sha,i,today,
                                municipality=municipality,allow_january_rollover=rollover)
                            if not rec:
                                break
                            rec.update(extractor="native_program_layout_v1",
                                verification="official_native_text_exact_layout",
                                end_time=item.get("end_time"),review_status="auto_verified",
                                verified_at=today.isoformat())
                            native_records.append(rec)
                        if len(native_records)==len(native_items):
                            cache[native_cache_key(sha,i)]={"text":native}
                            vision.atomic_json(CACHE,cache)
                            for rec in native_records:
                                if rec["date_state"]=="expired":
                                    archived+=int(telda_archive_one(rec,history,today))
                                elif priority.day_of(rec["date"])<=today+dt.timedelta(days=120):
                                    verified[rec["id"]]=rec
                                    pending.pop(rec["id"],None)
                            info["first_read"]="native_program_layout_v1"
                            info["auto_verified"]=len(native_records)
                            read.add(i)
                            done.add(i)
                            gaps.pop(str(i),None)
                            failures.pop(str(i),None)
                            continue
                    if first_key in cache:
                        first=cache[first_key]["output"]
                        info["first_read"]="cached"
                    elif not api:
                        info["first_read"]="requires_key"
                        continue
                    elif not budget_ok(report,args):
                        info["first_read"]="budget"
                        continue
                    else:
                        image,_=vision.render_page_jpeg(file,i)
                        reserve_call(report)
                        first,usage=vision.call_openai_vision(
                            image,year,entry["title"],vision.MODEL,key,sess,
                            municipality=municipality,allow_january_rollover=rollover,
                            instructions=municipal_first_prompt())
                        charge(report,usage)
                        cache[first_key]={"output":first,"usage":usage}
                        vision.atomic_json(CACHE,cache)
                        info["first_read"]="ai_vision"
                    accepted=[]
                    for item in first.get("events",[]):
                        if not isinstance(item,dict):
                            continue
                        record,err=vision.validate_candidate(
                            item,year,entry["title"],url,sha,i,today,
                            municipality=municipality,allow_january_rollover=rollover)
                        if record:
                            record["extractor"]="ai_vision"
                            if record["date_state"]=="expired":
                                archived+=int(telda_archive_one(record,history,today))
                            else:
                                pending[record["id"]]=record
                                accepted.append(record)
                    info["candidates_for_review"]=len(accepted)
                    complete=True
                    # An empty first reading must not hide a schedule. A second
                    # read is also required for apparent schedules or scanned pages.
                    if accepted or first.get("events") or first.get("page_is_program") or score>=2 or len(native)<80:
                        if second_key in cache:
                            second=cache[second_key]["output"]
                            info["second_read"]="cached"
                        elif not api or not budget_ok(report,args):
                            complete=False
                            second=None
                            info["second_read"]="budget_or_key"
                        else:
                            image,_=vision.render_page_jpeg(file,i)
                            reserve_call(report)
                            second,usage=vision.call_openai_vision(
                                image,year,entry["title"],vision.MODEL,key,sess,
                                instructions=telda_second_prompt(),municipality=municipality,
                                allow_january_rollover=rollover)
                            charge(report,usage)
                            cache[second_key]={"output":second,"usage":usage}
                            vision.atomic_json(CACHE,cache)
                            info["second_read"]="independent_vision"
                        if second is not None:
                            if first.get("page_is_program") and second.get("page_is_program"):
                                matches=gate.approved_candidates(first["events"],second["events"],today=today)
                            else:
                                matches=[]
                            # Keep independently detected unconfirmed acts in review too.
                            for item in second.get("events",[]):
                                if not isinstance(item,dict):
                                    continue
                                rec,err=vision.validate_candidate(item,year,entry["title"],url,sha,i,today,
                                    municipality=municipality,allow_january_rollover=rollover)
                                if rec and rec["date_state"]=="upcoming":
                                    rec["extractor"]="ai_vision"
                                    pending.setdefault(rec["id"],rec)
                            confirmed=set()
                            for item in matches:
                                rec,err=vision.validate_candidate(
                                    item,year,entry["title"],url,sha,i,today,
                                    municipality=municipality,allow_january_rollover=rollover)
                                if rec and rec["id"] in pending:
                                    rec["extractor"]="ai_vision"
                                    rec["review_status"]="auto_verified"
                                    rec["verification"]="two_independent_visual_passes"
                                    rec["verified_at"]=today.isoformat()
                                    verified[rec["id"]]=rec
                                    confirmed.add(rec["id"])
                            info["auto_verified"]=len(confirmed)
                            issue=coverage_gap(first,second,confirmed,pending,url,i,today,native,score,
                                expected=program_text.future_timed_rows(native,year,today,rollover=rollover))
                            if issue:
                                gaps[str(i)]=issue
                                info["coverage_review"]=issue
                            else:
                                gaps.pop(str(i),None)
                    if complete:
                        # done_pages is the historical evidence gate; read_pages
                        # records actual coverage, independent of verified acts.
                        read.add(i)
                        done.add(i)
                        failures.pop(str(i),None)
                except (ValueError,RuntimeError,PermissionError,requests.RequestException) as exc:
                    previous=failures.get(str(i),{})
                    attempts=min(7,int(previous.get("attempts",0))+1)
                    failures[str(i)]={
                        "attempts":attempts,
                        "last_error_type":type(exc).__name__,
                        "retry_after":(today+dt.timedelta(days=min(attempts,3))).isoformat(),
                    }
                    info["error_type"]=type(exc).__name__
                    info["error_detail"]=str(exc)[:180]
                    info["retry_after"]=failures[str(i)]["retry_after"]
                    report["errors"].append({
                        "municipality":municipality,"pdf_url":url,
                        "pdf_page":i+1,"error_type":type(exc).__name__,"detail":str(exc)[:180]})
                    # Other pages and the already-verified acts remain intact.
                finally:
                    # A per-page commit is vital: a later model failure must
                    # never erase the source-proof checkpoint from earlier pages.
                    checkpoint["sha"]=sha
                    checkpoint["done_pages"]=sorted(done)
                    checkpoint["read_pages"]=sorted(read)
                    checkpoint["scan_finished"]=len(read)==len(pdf.pages)
                    checkpoint["complete"]=checkpoint["scan_finished"] and not gaps
                    checkpoint["checked_at"]=today.isoformat()
                    state[uid]=checkpoint
                    vision.atomic_json(STATE,state)
                    vision.atomic_json(REVIEW,sorted(pending.values(),key=lambda r:(r["date"],r["id"])))
                    vision.atomic_json(VERIFIED,sorted(verified.values(),key=lambda r:(r["date"],r["id"])))
                    vision.atomic_json(ARCHIVE,sorted(history.values(),key=lambda r:(r.get("date",""),r["id"])))
            checkpoint["sha"]=sha
            checkpoint["done_pages"]=sorted(done)
            checkpoint["read_pages"]=sorted(read)
            checkpoint["scan_finished"]=len(read)==len(pdf.pages)
            checkpoint["complete"]=checkpoint["scan_finished"] and not gaps
            checkpoint["checked_at"]=today.isoformat()
            state[uid]=checkpoint
        except (ValueError,RuntimeError,PermissionError,requests.RequestException) as exc:
            report["errors"].append({"municipality":municipality,"pdf_url":url,
                                     "error_type":type(exc).__name__,"detail":str(exc)[:180]})
    report["coverage_review"]=[{"municipality":e.get("municipality"),"pdf_url":e.get("pdf_url"),
        "pending_pages":state.get(priority.doc_id(e["pdf_url"]),{}).get("coverage_review",{})}
        for e in index.get("programs",[]) if e.get("pdf_url") and sources.active_program(e,today)
        and state.get(priority.doc_id(e["pdf_url"]),{}).get("coverage_review")]
    report["archived_this_run"]=archived
    report["pending_review_count"]=len(pending)
    report["auto_verified_count"]=len(verified)
    report["archived_count"]=len(history)
    for path,records in ((REVIEW,pending),(VERIFIED,verified),(ARCHIVE,history)):
        vision.atomic_json(path,sorted(records.values(),key=lambda e:(e.get("date",""),e["id"])))
    vision.atomic_json(STATE,state)
    vision.atomic_json(REPORT,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return report

def telda_archive_one(record,history,today):
    key="|".join((record["id"],record.get("pdf_sha256",""),"pending_review"))
    if key in history:
        return False
    history[key]={**record,"date_state":"expired","review_status":"archived",
                  "archived_from":"pending_review","archived_on":today.isoformat()}
    return True

def telda_archive(today,pending,verified,history):
    count=0
    for label,items in (("pending_review",pending),("auto_verified",verified)):
        for item_id,record in list(items.items()):
            day=priority.day_of(record.get("date"))
            if day and day<today:
                key="|".join((record["id"],record.get("pdf_sha256",""),label))
                if key not in history:
                    history[key]={**record,"date_state":"expired","review_status":"archived",
                                  "archived_from":label,"archived_on":today.isoformat()}
                    count+=1
                del items[item_id]
    return count

def budget_ok(report,args):
    return (report["api_calls"]<args.max_api_calls
            and args.max_cost_usd-report["usage_usd"]>=.01)

def reserve_call(report):
    # Reserve before the remote call. Failed or incomplete API responses can
    # still incur token charges and must count toward the call limit.
    report["api_calls"]+=1

def charge(report,usage):
    report["usage_usd"]=round(report["usage_usd"]+vision.response_usage_cost(usage),7)

def native_cache_key(sha,page):
    return f"{sha}/{page}/native_program_layout_v1"

def trusted_native(item,entry,state,cache,today):
    """Reparse the official native text cached against the downloaded PDF SHA."""
    if item.get("verification")!="official_native_text_exact_layout" or item.get("review_status")!="auto_verified":
        return False
    url=entry.get("pdf_url")
    sha=item.get("pdf_sha256","")
    page=item.get("pdf_page")
    if item.get("pdf_url")!=url or not re.fullmatch(r"[a-f0-9]{64}",sha) or type(page)!=int or page<1:
        return False
    ck=state.get(priority.doc_id(url),{})
    if ck.get("sha")!=sha or page-1 not in ck.get("done_pages",[]):
        return False
    native=cache.get(native_cache_key(sha,page-1),{}).get("text")
    if not isinstance(native,str):
        return False
    year=entry["year"]
    rollover=sources.year_rollover(url,year)
    rows,coverage=program_text.parse(native,year,rollover=rollover)
    if coverage["ambiguous_lines"]:
        return False
    for row in rows:
        rec,err=vision.validate_candidate(row,year,entry["title"],url,sha,page-1,today,
            municipality=entry["municipality"],allow_january_rollover=rollover)
        if rec and today<=priority.day_of(rec["date"])<=today+dt.timedelta(days=120) and all(
            item.get(k)==rec.get(k) for k in ("id","title","date","time","venue","type","municipality","evidence","admission_type","admission_details")
        ) and item.get("end_time")==row.get("end_time"):
            return True
    return False

def municipal_first_prompt():
    return vision.SYSTEM_PROMPT + (
        " Lee TODO el programa, de principio a fin, no solo el evento destacado. "
        "Cada actuación, taller, pasacalles, photocall, espectáculo o bloque horario "
        "de actividades permanentes es una cita propia por día y hora. "
        "Desglosa listas de fechas y sesiones de mañana y tarde con horarios explícitos. "
        "Nunca uses el título del cartel como sustituto de sus actividades. "
        "Un recinto general inequívocamente indicado en la página puede aplicarse "
        "a cada acto bajo ese encabezado; no inventes un recinto. "
        "Si hay cierre explícito, no crees evento para ese día."
    )

def telda_second_prompt():
    return telde.SECOND_PROMPT + (
        " Cuenta y contrasta TODAS las citas, incluidos horarios repetidos, talleres, "
        "photocalls, pasacalles y sesiones separadas del mismo día. "
        "Usa el recinto común solo cuando esté claramente indicado y se aplique a ese bloque. "
        "No conviertas el programa general en una sola actividad."
    )

def coverage_gap(first,second,confirmed,pending,url,page,today,native,score,*,expected=0):
    """Report unconfirmed sessions without withdrawing independently proven ones."""
    upcoming=[r for r in pending.values() if r.get("pdf_url")==url
              and r.get("pdf_page")==page+1 and
              today<= (priority.day_of(r.get("date")) or dt.date.min)
                     <=today+dt.timedelta(days=120)]
    unverified=[r["id"] for r in upcoming if r["id"] not in confirmed]
    reasons=[]
    if unverified:
        reasons.append("individual_sessions_without_two_matching_reads")
    if bool(first.get("page_is_program"))!=bool(second.get("page_is_program")):
        reasons.append("readers_disagree_about_program_page")
    # Native date/time signal is a review hint, never a publishable event.
    if score>=2 and not upcoming and not confirmed:
        reasons.append("dated_schedule_but_no_upcoming_sessions")
    if len(native)<80 and not upcoming and not confirmed and not first.get("events") and not second.get("events"):
        reasons.append("image_only_page_without_detected_sessions")
    if expected>len(confirmed):
        reasons.append("more_timed_rows_than_confirmed_sessions")
    if not reasons:
        return None
    return {"reasons":reasons,"unverified_count":len(unverified),
            "candidate_ids":unverified,"confirmed_count":len(confirmed),
            "native_timed_rows":expected}


if __name__=="__main__":
    run()
