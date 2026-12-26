"""Regression tests for three allowlisted official municipal PDF sources."""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import municipal_pdf_sources as sources
import municipal_pdf_auto as auto
import telde_pdf_vision as vision
import telde_pdf_verified as verified
import telde_pdf_integrity as integrity
import municipal_program_text as program_text
import telde_pdf_priority as priority
import refresh_municipal_pdf_index as refresh

DAY=dt.date(2026,10,27)
ST="Santa Lucía de Tirajana"
URL=sources.SOURCES[ST]["known_pdf"]["2026"]
SHA="f"*64
EVENT={"title":"Concierto de música popular","date":"2026-10-30",
       "time":"21:00","venue":"Recinto Ferial de Vecindario",
       "type":"musica","admission_type":"unknown","admission_details":None,
       "evidence":"30 octubre, concierto de música popular, 21:00 Recinto Ferial de Vecindario"}

class Html:
    status_code=200
    text="User-agent: *\nAllow: /\n"
    content=b""
class FakeHttp:
    def __init__(self,body):self.body=body
    def get(self,url,**kwargs):
        o=Html()
        if "robots.txt" not in url:
            o.content=self.body.encode("utf8")
        return o

class MultiMunicipalPdfTests(unittest.TestCase):
    def test_sources_have_strict_official_pdf_urls(self):
        self.assertEqual(set(sources.SOURCES),{"Agüimes","Gáldar",ST,sources.SBT})
        for municipio,spec in sources.SOURCES.items():
            good=spec.get("known_pdf",{}).get("2026",sources.SBT_NAVIDAD)
            self.assertTrue(sources.verified_pdf(good,municipio,2026))
            self.assertFalse(sources.verified_pdf(good,municipio,2027))
            for bad in (good.replace("https://","http://"),good+"?x=1",
                        good.replace(spec["host"],"evil.example"),
                        good.replace("/"+good.rsplit("/",1)[1],"/%2e%2e/"+good.rsplit("/",1)[1])):
                self.assertFalse(sources.verified_pdf(bad,municipio,2026))

    def test_discovery_ignores_annexes_and_external_pdf(self):
        html=f'''<main>
        <a href="{URL}">Descargar programa de Fiestas San Rafael 2026</a>
        <a href="https://evil.example/san-rafael-programa.pdf">Programa San Rafael</a>
        <a href="https://www.santaluciagc.com/wp-content/uploads/2026/10/anexo.pdf">BASES DE ELECCIÓN ROMERA</a>
        </main>'''
        result=sources.discover(FakeHttp(html),ST,2026)
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["pdf_url"],URL)
        self.assertFalse(result[0]["event_date_verified"])

    def test_known_ends_skip_historical_pdf_but_keep_future(self):
        cat=sources.build_catalog(2026,FakeHttp("<main></main>"))
        self.assertGreaterEqual(len(cat["programs"]),3)
        chosen=auto.candidates(cat,DAY,{})
        self.assertEqual(chosen[0]["municipality"],ST)
        self.assertFalse(any(e.get("program_end_hint")=="2026-10-13" for e in chosen))
        self.assertFalse(any(e.get("program_end_hint")=="2026-07-26" for e in chosen))

    def test_existing_telde_decoder_remains_telde_by_default(self):
        url="https://www.telde.es/wp-content/uploads/2026/10/example.pdf"
        x,e=vision.validate_candidate(EVENT,2026,"Ejemplo",url,SHA,1,DAY)
        self.assertIsNone(e)
        self.assertEqual(x["municipality"],"Telde")
        y,e=vision.validate_candidate(EVENT,2026,"San Rafael",URL,SHA,1,DAY,
                                      municipality=ST)
        self.assertIsNone(e)
        self.assertEqual(y["municipality"],ST)
        self.assertTrue(y["id"].startswith("municipal-pdf-"))

    def test_double_visual_integrity_for_santa_lucia(self):
        first=dict(EVENT)
        second={**first,"evidence":"30 octubre 21:00 Concierto de música popular en Recinto Ferial de Vecindario"}
        approved=verified.approved_candidates([first],[second],today=DAY)
        self.assertEqual(len(approved),1)
        record,error=vision.validate_candidate(approved[0],2026,"San Rafael",
                                     URL,SHA,0,DAY,municipality=ST)
        self.assertIsNone(error)
        record["review_status"]="auto_verified"
        record["verification"]="two_independent_visual_passes"
        key=f"{SHA}/0/{vision.MODEL}/{auto.VERSION}"
        cache={
            key+"/ai_vision":{"output":{"events":[first],"page_is_program":True}},
            key+"/independent_double_read":{"output":{"events":[second],"page_is_program":True}}
        }
        state={hashlib.sha256(URL.encode()).hexdigest()[:16]:
               {"sha":SHA,"done_pages":[0]}}
        self.assertTrue(integrity.trusted(record,{URL},state,cache,DAY,
                                         vision.MODEL,auto.VERSION))
        item=verified.approved_to_event(record)
        self.assertEqual(item["municipality"],ST)
        self.assertIn(ST,item["source_name"])
        self.assertEqual(item["source_url"],URL)
        self.assertIsNone(item["free"])
        self.assertFalse(integrity.trusted(record,{URL},{},cache,DAY,
                                          vision.MODEL,auto.VERSION))

    def test_state_and_queue_empty_on_archive_only_without_network(self):
        with tempfile.TemporaryDirectory() as d:
            t=Path(d)
            index=t/"index.json"
            index.write_text(json.dumps(sources.build_catalog(2026,FakeHttp("<main></main>"))),
                             encoding="utf8")
            changes={auto.INDEX:index,auto.STATE:t/"state.json",auto.REVIEW:t/"pending.json",
                     auto.VERIFIED:t/"verified.json",auto.ARCHIVE:t/"archive.json",
                     auto.CACHE:t/"cache.json",auto.REPORT:t/"report.json"}
            from contextlib import ExitStack
            with ExitStack() as stack:
                for attribute,file in (("INDEX",index),("STATE",t/"state.json"),
                    ("REVIEW",t/"pending.json"),("VERIFIED",t/"verified.json"),
                    ("ARCHIVE",t/"archive.json"),("CACHE",t/"cache.json"),
                    ("REPORT",t/"report.json")):
                    stack.enter_context(patch.object(auto,attribute,file))
                with patch.object(sources,"robots_for",side_effect=AssertionError("network!")):
                    report=auto.run(["--archive-only"],today=DAY)
            self.assertEqual(report["api_calls"],0)
            self.assertEqual(report["documents"],[])
            self.assertEqual(json.loads((t/"pending.json").read_text()),[])

    def test_page_selection_prefers_future_schedule_sections(self):
        class Page:
            def __init__(self,t):self.t=t
            def extract_text(self):return self.t
        class Doc:
            pages=[Page("Saluda del Alcalde"),Page("MARTES 27 DE OCTUBRE 18:00 h. Actuación"),
                   Page("MIÉRCOLES 30 DE SEPTIEMBRE 18:00 h. Teatro"),
                   Page("VIERNES 30 DE OCTUBRE 21:30 h. Verbena")]
        result=auto.page_scores(Doc(),2026,DAY)
        self.assertEqual([x[0] for x in result[:2]],[1,3])

    def test_christmas_links_are_inventory_not_published_events(self):
        cat=sources.build_catalog(2026,FakeHttp("<main></main>"))
        rows=[e for e in cat["programs"] if e["discovery"]=="official_christmas_pdf_link_2026"]
        self.assertEqual(len(rows),4)
        self.assertTrue(all(not e["event_date_verified"] for e in rows))
        self.assertTrue(all(sources.verified_pdf(e["pdf_url"],e["municipality"],2026) for e in rows))
        self.assertEqual(cat["events_imported"],0)


    def test_sbt_discovers_joomla_pdf_inside_official_article(self):
        article="https://www.maspalomas.com/mnunotcultura/3140-2026-cu-navidades-del-mundo"
        pdf="https://www.maspalomas.com/images/stories/documents/Cultura/Programacion/2026/20261201_CU_Maspalomas%20Escenica.pdf"
        class Pages:
            def get(self,url,**kwargs):
                o=Html()
                if url==article:
                    o.content=f'<iframe src="{pdf}"></iframe>'.encode()
                elif "robots.txt" not in url:
                    o.content=f'<a href="{article}">Programa de Navidad</a>'.encode()
                return o
        rows=sources.discover(Pages(),sources.SBT,2026)
        self.assertEqual([r["pdf_url"] for r in rows],[pdf])
        self.assertEqual(rows[0]["official_index_url"],article)
        self.assertEqual(priority.upload_age_months(pdf,dt.date(2027,1,1)),1)
        self.assertFalse(sources.verified_pdf(pdf,sources.SBT,2027))

    def test_cross_year_selection_and_explicit_january_evidence(self):
        pdf="https://www.maspalomas.com/images/stories/documents/Cultura/Programacion/2026/20261201_Programa.pdf"
        row={"municipality":sources.SBT,"year":2026,"pdf_url":pdf,"title":"Programa"}
        jan=dt.date(2027,1,1)
        self.assertTrue(sources.active_program(row,jan))
        self.assertIn(row,auto.candidates({"programs":[row]},jan,{}))
        act={**EVENT,"date":"2027-01-03","evidence":"3 de enero 21:00 Concierto de música popular, Recinto Ferial"}
        self.assertIsNotNone(vision.validate_candidate(act,2026,"Programa",pdf,SHA,0,jan,
            municipality=sources.SBT,allow_january_rollover=True)[0])
        self.assertIsNone(vision.validate_candidate(act,2026,"Programa",pdf,SHA,0,jan,
            municipality=sources.SBT)[0])
        self.assertIsNone(vision.validate_candidate({**act,"evidence":"Concierto de música popular Recinto Ferial"},
            2026,"Programa",pdf,SHA,0,jan,municipality=sources.SBT,allow_january_rollover=True)[0])
        class Page:
            def extract_text(self):return "DOMINGO 3 DE ENERO\n19:00 h Banda infantil"
        class Doc:
            pages=[Page()]
        self.assertEqual(auto.page_scores(Doc(),2026,jan,rollover=True)[0][3],dt.date(2027,1,3))

    def test_previous_december_inventory_survives_new_year(self):
        row={"municipality":sources.SBT,"year":2026,"pdf_url":sources.SBT_NAVIDAD,
             "program_end_hint":"2027-01-03","program_end_evidence_url":sources.SBT_NAVIDAD}
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"index.json"
            out.write_text(json.dumps({"programs":[row]}))
            with patch.object(refresh,"OUT",out):
                result=refresh.update(today=dt.date(2027,1,1),session=FakeHttp("<main></main>"))
            self.assertIn(row,result["programs"])

    def test_exact_reviewed_program_not_reimported_under_new_titles(self):
        cat=sources.build_catalog(2026,FakeHttp("<main></main>"))
        row=next(r for r in cat["programs"] if r["pdf_url"]==sources.SBT_NAVIDAD)
        self.assertEqual(row["program_end_hint"],"2027-01-03")
        self.assertNotIn(row,auto.candidates(cat,dt.date(2026,12,26),{}))
        self.assertFalse(sources.already_reviewed(sources.SBT_NAVIDAD.replace("_ok.pdf","_rev2.pdf"),dt.date(2026,12,26)))

    def test_native_program_two_days_and_repeated_sessions(self):
        pdf="https://www.maspalomas.com/images/stories/documents/Cultura/Programacion/2026/20261201_Programa.pdf"
        text="Lugar: Parque del Sur, Maspalomas\nSábado 26 de diciembre\n17:00 h Taller de manualidades\n18:00–20:00 h Photocall infantil\n19:00 h Taller de manualidades\nDomingo 3 de enero\n19:00 h Banda infantil"
        rows,coverage=program_text.parse(text,2026,rollover=True)
        self.assertEqual(coverage,{"timed_lines":4,"ambiguous_lines":0})
        self.assertEqual([r["time"] for r in rows],["17:00","18:00","19:00","19:00"])
        self.assertEqual(rows[1]["end_time"],"20:00")
        self.assertEqual(rows[-1]["date"],"2027-01-03")
        self.assertEqual(program_text.future_timed_rows(text,2026,dt.date(2026,12,26),rollover=True),4)
        today=dt.date(2026,12,26)
        rec,err=vision.validate_candidate(rows[1],2026,"Programa",pdf,SHA,0,today,
            municipality=sources.SBT,allow_january_rollover=True)
        self.assertIsNone(err)
        rec.update(verification="official_native_text_exact_layout",review_status="auto_verified",end_time="20:00")
        entry={"pdf_url":pdf,"year":2026,"municipality":sources.SBT,"title":"Programa"}
        state={priority.doc_id(pdf):{"sha":SHA,"done_pages":[0]}}
        cache={auto.native_cache_key(SHA,0):{"text":text}}
        self.assertTrue(auto.trusted_native(rec,entry,state,cache,today))
        self.assertFalse(auto.trusted_native({**rec,"time":"22:00"},entry,state,cache,today))
        self.assertFalse(auto.trusted_native(rec,entry,{},cache,today))
        self.assertEqual(verified.approved_to_event(rec)["end"],"2026-12-26T20:00:00")
        self.assertGreater(program_text.parse(text+"\nTexto no interpretable",2026,rollover=True)[1]["ambiguous_lines"],0)
        self.assertEqual(program_text.parse("26 de diciembre\n17:00 h Taller de manualidades",2026)[0],[])

    def test_offline_runner_publishes_all_explicit_native_sessions(self):
        pdf="https://www.maspalomas.com/images/stories/documents/Cultura/Programacion/2026/20261201_Programa.pdf"
        row={"municipality":sources.SBT,"year":2026,"pdf_url":pdf,"title":"Programa"}
        class Page:
            def extract_text(self):
                return ("Lugar: Parque del Sur, Maspalomas\nSábado 26 de diciembre\n"
                        "17:00 h Taller de manualidades\n18:00–20:00 h Photocall infantil\n"
                        "19:00 h Taller de manualidades")
        class Pdf:
            pages=[Page()]
        from contextlib import ExitStack
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            index=root/"index.json"
            index.write_text(json.dumps({"programs":[row]}))
            with ExitStack() as stack:
                for attr,file in (("INDEX",index),("STATE",root/"state.json"),("WORK",root),
                    ("REVIEW",root/"pending.json"),("VERIFIED",root/"verified.json"),
                    ("ARCHIVE",root/"archive.json"),("CACHE",root/"cache.json"),("REPORT",root/"report.json")):
                    stack.enter_context(patch.object(auto,attr,file))
                stack.enter_context(patch.object(sources,"robots_for",return_value=None))
                stack.enter_context(patch.object(vision,"download_pdf",return_value=(root/"file.pdf",SHA,120)))
                stack.enter_context(patch.object(auto,"PdfReader",return_value=Pdf()))
                stack.enter_context(patch.object(vision,"call_openai_vision",side_effect=AssertionError("unexpected paid API")))
                report=auto.run([],today=dt.date(2026,12,26))
            self.assertEqual(report["api_calls"],0)
            self.assertEqual(report["auto_verified_count"],3)
            state=json.loads((root/"state.json").read_text())
            self.assertTrue(state[priority.doc_id(pdf)]["complete"])
            cache=json.loads((root/"cache.json").read_text())
            for rec in json.loads((root/"verified.json").read_text()):
                self.assertTrue(auto.trusted_native(rec,row,state,cache,dt.date(2026,12,26)))

    def test_coverage_gap_does_not_count_page_as_fully_reviewed(self):
        pending={"a":{"id":"a","pdf_url":URL,"pdf_page":1,"date":"2026-10-30"}}
        result=auto.coverage_gap({"page_is_program":True},{"page_is_program":True},set(),pending,URL,0,DAY,"",3)
        self.assertEqual(result["unverified_count"],1)
        self.assertIn("individual_sessions_without_two_matching_reads",result["reasons"])
        self.assertIsNone(auto.coverage_gap({"page_is_program":True},{"page_is_program":True},{"a"},pending,URL,0,DAY,"lista completa",3))
        self.assertIn("more_timed_rows_than_confirmed_sessions",auto.coverage_gap({"page_is_program":True},{"page_is_program":True},{"a"},pending,URL,0,DAY,"lista completa",3,expected=4)["reasons"])
if __name__=="__main__":
    unittest.main()
