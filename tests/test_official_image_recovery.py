"""Image recovery respects exact event identity and refuses generic artwork."""
import sys
import unittest
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import official_image_recovery as media


class OfficialImageRecoveryTests(unittest.TestCase):
    def test_stage_image_is_exact_and_published(self):
        e={"source_url":"https://auditorioalfredokraus.es/evento/ejemplo",
           "title":"Concierto de prueba","start":"2027-01-03T19:00:00"}
        d={"published":True,"public_url":e["source_url"],"title":e["title"],
           "shows":[{"start_date":"2027-01-03"}],
           "main_image":{"active":True,"urlThumb":"https://api.auditorioteatrolaspalmasgc.es/storage/12/conversions/abc-thumb.jpg"}}
        self.assertIn("/_ipx/f_webp/",media.stage_image(e,d))
        self.assertEqual(media.stage_image(e,{**d,"title":"Other"}),"")
        self.assertEqual(media.stage_image(e,{**d,"shows":[]} ),"")
        self.assertEqual(media.stage_image(e,{**d,"main_image":{"urlThumb":"https://example.com/abc.jpg"}}),"")
    def test_exact_article_only(self):
        e={"source_url":"https://lpacultura.com/events/123-evento","title":"Cabalgata de Reyes"}
        soup=BeautifulSoup('<meta property="og:title" content="Cabalgata de Reyes"><meta property="og:image" content="/img/actividades/img-share.jpg"><meta property="og:image" content="https://lpacultura.com/storage/events/abcd123.jpg">',"html.parser")
        self.assertEqual(media.article_image(e,soup),"https://lpacultura.com/storage/events/abcd123.jpg")
        self.assertEqual(media.article_image({**e,"title":"Otro evento"},soup),"")
        self.assertEqual(media.source_kind("https://lpacultura.com/pages/downloads"),"")
        self.assertEqual(media.source_kind("https://lpacultura.com.evil.example/events/123-evento"),"")
    def test_group_and_preserve(self):
        base={"source_url":"https://eventos.santabrigida.es/eventos/actividad/","title":"Actividad",
              "source_name":"Ayuntamiento","start":"2027-01-03"}
        events=[dict(base),{**base,"start":"2027-01-04"},{**base,"image_url":"original"}]
        report=media.apply(events,fetch=lambda e:"https://eventos.santabrigida.es/wp-content/uploads/2027/01/cartel.jpg")
        self.assertEqual(report["recovered"],2)
        self.assertEqual(report["checked_pages"],1)
        self.assertEqual(events[2]["image_url"],"original")
        self.assertEqual(events[0]["image_status"],"official_remote")

    def test_existing_link_audit_repairs_only_confirmed_missing(self):
        base={"source_url":"https://eventos.santabrigida.es/eventos/actividad/",
              "source_name":"Ayuntamiento","title":"Actividad","start":"2027-01-03",
              "image_status":"official_remote"}
        broken={**base,"image_url":"https://eventos.santabrigida.es/wp-content/uploads/2027/01/old.jpg"}
        temporary={**base,"image_url":"https://eventos.santabrigida.es/wp-content/uploads/2027/01/temporary.jpg"}
        report=media.audit_existing([broken,temporary],check=lambda u:"not_found" if "old.jpg" in u else "deferred",
                fetch=lambda e:"https://eventos.santabrigida.es/wp-content/uploads/2027/01/new.jpg")
        self.assertEqual(report["repaired"],1)
        self.assertEqual(report["not_found"],1)
        self.assertTrue(broken["image_url"].endswith("new.jpg"))
        self.assertTrue(temporary["image_url"].endswith("temporary.jpg"))
