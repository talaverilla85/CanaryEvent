import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import cabildo_public as cabildo
import sync_events as app

def page(title,municipio,date_label,time_label,venue="Teatro Municipal",status="EventScheduled"):
    return f'''<!doctype html><html><main>
      <h1 class="event-detail__title">{title}</h1>
      <div class="event-detail__details-list">
        <p class="event-detail__text">{venue}</p>
        <p class="event-detail__text">{municipio}</p>
        <p class="event-detail__text">{date_label}</p>
        <p class="event-detail__text">{time_label}</p>
      </div>
      <script type="application/ld+json">{{"@type":"Event","eventStatus":"https://schema.org/{status}"}}</script>
    </main></html>'''

class OfficialCatalogTests(unittest.TestCase):
    def test_exact_date_with_hour(self):
        day=app.TODAY+dt.timedelta(days=2)
        e=cabildo.extract_factual_event(page("Concierto Popular","Ingenio",day.strftime("%d/%m/%Y"),"20:30 - 22:00"),
           "https://www.eventosgrancanaria.com/event/E-20261024-0001/ejemplo",app.TODAY,app.PLACES,app.norm,app.category)
        self.assertEqual(e["start"],day.isoformat()+"T20:30:00")
        self.assertEqual(e["end"],day.isoformat()+"T22:00:00")
        self.assertEqual(e["municipality"],"Ingenio")
    def test_date_only_not_midnight(self):
        day=app.TODAY+dt.timedelta(days=5)
        e=cabildo.extract_factual_event(page("Mercado Artesano","Arucas",day.strftime("%d/%m/%Y"),"00:00 - 00:00"),
           "https://www.eventosgrancanaria.com/event/E-20261024-0002/ejemplo",app.TODAY,app.PLACES,app.norm,app.category)
        self.assertEqual(e["start"],day.isoformat())
        self.assertIsNone(e["end"])
    def test_event_period_is_not_fake_sessions(self):
        a=app.TODAY-dt.timedelta(days=8)
        b=app.TODAY+dt.timedelta(days=10)
        dates=a.strftime("%d/%m/%Y")+" - "+b.strftime("%d/%m/%Y")
        e=cabildo.extract_factual_event(page("Exposición de Arte","Telde",dates,"00:00 - 00:00"),
           "https://www.eventosgrancanaria.com/event/E-20261024-0003/ejemplo",app.TODAY,app.PLACES,app.norm,app.category)
        self.assertEqual(e["start"],a.isoformat())
        self.assertEqual(e["end"],b.isoformat())
        self.assertIn("Periodo",e["details"])
    def test_no_municipality_skips_page(self):
        day=app.TODAY+dt.timedelta(days=1)
        e=cabildo.extract_factual_event(page("Algo Cultural","Inventado",day.strftime("%d/%m/%Y"),"18:00 - 19:00"),
           "https://www.eventosgrancanaria.com/event/E-20261024-0004/ejemplo",app.TODAY,app.PLACES,app.norm,app.category)
        self.assertIsNone(e)
    def test_fresh_scans_report_normal_idle_cycle(self):
        import sqlite3
        from unittest.mock import patch
        now="2026-10-27T10:00:00+00:00"
        day=dt.date(2026,10,27)
        urls=[f"https://www.eventosgrancanaria.com/event/E-20261027-{i:04d}/evento" for i in range(25)]
        with sqlite3.connect(":memory:") as conn:
            app.init(conn)
            conn.execute("""CREATE TABLE cabildo_scans(
                url TEXT PRIMARY KEY,checked_at TEXT NOT NULL,outcome TEXT NOT NULL,
                image_inspected INTEGER NOT NULL,facts_inspected INTEGER NOT NULL)""")
            conn.executemany("INSERT INTO cabildo_scans VALUES(?,?,?,1,1)",
                             [(url,now,"valid") for url in urls])
            with patch.object(cabildo,"scan_allowed"),patch.object(cabildo,"list_public_events",return_value=[(u,day) for u in urls]):
                report=cabildo.synchronize(conn,now,day,app.PLACES,app.norm,app.category,
                                           lambda c,e:"unchanged")
        self.assertEqual(report["eligible_urls"],25)
        self.assertEqual(report["skipped_recent"],25)
        self.assertEqual(report["due_urls"],0)
        self.assertEqual(report["scanned"],0)
        self.assertEqual(report["queued_remaining"],0)
        self.assertEqual(report["error"],"")


class ShellMetadataTests(unittest.TestCase):
    def shell(self,url,**changes):
        import json
        node={"@type":"Event","url":url,"name":"Navidades del Mundo: Encendido de Navidad y Concierto de The Jacksons",
            "startDate":"2026-12-06","endDate":"2026-12-06","eventStatus":"https://schema.org/EventScheduled",
            "location":{"name":"San Bartolomé de Tirajana","address":{"addressLocality":"San Bartolomé de Tirajana"}},
            "image":[cabildo.BASE+"/controlpanel/files/gridfs/6b0945c81f545e370d384e09"]}
        node.update(changes)
        return '<script type="application/ld+json">'+json.dumps(node)+'</script>'

    def extract(self,html,url=cabildo.JACKSON_URL):
        return cabildo.extract_factual_event(html,url,dt.date(2026,12,1),app.PLACES,app.norm,app.category)

    def test_shell_keeps_unresolved_candidate_without_inventing_clock_or_place(self):
        e=self.extract(self.shell(cabildo.JACKSON_URL))
        self.assertEqual(e["start"],"2026-12-06")
        self.assertFalse(cabildo.venue_quality.named_venue(e))
        self.assertEqual(e["image_status"],"official_remote")
        self.assertIsNone(self.extract(self.shell("https://another.example/")))
        self.assertIsNone(self.extract(self.shell(cabildo.JACKSON_URL,startDate="2026-02-31")))
        self.assertEqual(self.extract(self.shell(cabildo.JACKSON_URL,eventStatus="https://schema.org/EventCancelled"))["status"],"cancelled")

    def test_corroborated_concert_has_real_hour_place_price_and_not_lighting_time(self):
        from bs4 import BeautifulSoup
        html=self.shell(cabildo.JACKSON_URL); e=self.extract(html)
        announcement=BeautifulSoup("<p>Respecto a las Navidades del Mundo 2026 el próximo 6 de diciembre, el encendido a las 19:00 horas tendrá a Los Jackson, que ofrecerán un concierto gratuito en el Campo n.º 1 de la Ciudad Deportiva Maspalomas a partir de las 21:00 horas.</p>","html.parser")
        result=cabildo.corroborate_jacksons(e,BeautifulSoup(html,"html.parser"),cabildo.JACKSON_URL,dt.date(2026,12,1),lambda u:announcement,app.norm)
        self.assertEqual(result["start"],"2026-12-06T21:00:00")
        self.assertEqual(result["venue"],cabildo.JACKSON_VENUE)
        self.assertEqual(result["free"],1)
        self.assertIsNone(result["end"])
        self.assertEqual(result["organizer_url"],cabildo.JACKSON_ARTICLE)
        self.assertEqual(app.verified_venue_coordinates.resolve(result["municipality"],result["venue"],app.PLACES)[2],"venue")
        invalid=cabildo.corroborate_jacksons(self.extract(html),BeautifulSoup(html,"html.parser"),cabildo.JACKSON_URL,dt.date(2026,12,1),lambda u:BeautifulSoup("<p>Otro anuncio a las 21:00 horas</p>","html.parser"),app.norm)
        self.assertEqual(invalid["start"],"2026-12-06")

    def test_shell_does_not_erase_precise_facts_from_previous_visible_page(self):
        import sqlite3
        conn=sqlite3.connect(":memory:");conn.row_factory=sqlite3.Row;app.init(conn)
        e=self.extract(self.shell(cabildo.JACKSON_URL));e.update(start="2026-12-06T19:00:00",venue="Auditorio Parque del Sur",details="Programa oficial completo con horario, entrada y ubicación concretos para asistir al concierto, actividades familiares y encendido de la Navidad.",free=1,price="Gratis")
        app.upsert(conn,e)
        incomplete=self.extract(self.shell(cabildo.JACKSON_URL))
        new=cabildo.preserve_shell_facts(conn,incomplete,app.norm)
        self.assertEqual(new["start"],e["start"]);self.assertEqual(new["venue"],e["venue"]);self.assertEqual(new["price"],"Gratis");self.assertEqual(new["details"],e["details"])

if __name__=="__main__":unittest.main()
