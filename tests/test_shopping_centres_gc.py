"""Official retail-centre events must be dated, unique and never advertising."""
import datetime as dt
import sqlite3
import sys
import unittest
from pathlib import Path

from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import shopping_centres_gc as malls
import verified_venue_coordinates as coords

FIXTURE = """
<article>
<h1>Club Arenillo: programación Navidad 🎄</h1>
<p>NOVIEMBRE</p>
<p>Taller de bloques de construcción, horario de 17:00 a 20:00</p>
<ul><li>Viernes 21 de 17:00 a 20:00 h – Taller de bloques</li>
<li>Jueves 26</li><li>Viernes 27</li></ul>
<p>DICIEMBRE</p>
<ul>
<li>Viernes 4 de 17:00 a 20:00 h – Taller tazas de cacao</li>
<li>Sábado 5 de 11:00 a 14:00 h y de 17:00 a 20:00 h. – Taller de muñecos de nieve</li>
<li>Jueves 10 de 17:00 a 20:00 h – Rebajas Black Friday</li>
</ul>
<p>ENERO</p>
<ul><li>Sábado 2 de 17:00 a 20:00 h – GRAN RECEPCIÓN DE LOS REYES MAGOS</li></ul>
<p>Tren de renos del Polo Norte 🦌🚂</p>
<p>Diciembre:</p><ul>
<li>Del jueves 3 al sábado 5</li>
<li>Del viernes 18 al domingo 20</li></ul>
<p>Enero:</p>
<ul><li>Del sábado 2 al lunes 4</li></ul>
</article>
"""


class ChristmasShoppingCentreTests(unittest.TestCase):
    def parse(self, html=FIXTURE, today=dt.date(2026, 11, 23)):
        return malls.extract_las_arenas(BeautifulSoup(html,"html.parser"),today,2026)

    def test_explicit_sessions_and_trains_and_year_boundary(self):
        result=self.parse()
        titles={e["title"] for e in result}
        self.assertIn("Taller tazas de cacao · Navidad en Las Arenas",titles)
        self.assertIn("GRAN RECEPCIÓN DE LOS REYES MAGOS · Navidad en Las Arenas",titles)
        self.assertEqual(len(result),14)
        self.assertTrue(all("2026-11-21" not in e["start"] for e in result))
        self.assertTrue(any(e["start"]=="2027-01-04T17:00:00" for e in result))
        self.assertTrue(all(e["free"] is None and e["price"]=="" for e in result))
        self.assertTrue(all(e["source_url"]==malls.official_url(2026) for e in result))
        self.assertTrue(all("Horario anunciado" in e["details"] for e in result))
        self.assertTrue(all("para público infantil y familiar" in e["details"] for e in result))
        self.assertEqual(len({(e["title"],e["start"][:10]) for e in result}),len(result))

    def test_weekday_mismatch_is_not_reinterpreted_as_different_year(self):
        items=self.parse()
        self.assertFalse(any(e["start"][:10]=="2026-11-21" for e in items))
        self.assertTrue(any(e["start"][:10]=="2026-11-26" for e in items))

    def test_two_periods_are_explicit_not_assumed_continuous(self):
        e=next(e for e in self.parse() if e["title"].startswith("Taller de muñecos"))
        self.assertEqual(e["start"],"2026-12-05T11:00:00")
        self.assertIn("11:00–14:00, 17:00–20:00", e["details"])

    def test_rejects_undated_shopping_offers_and_untrusted_umbrella_pages(self):
        bad=FIXTURE.replace("Club Arenillo: programación Navidad", "Ofertas Black Friday")
        self.assertEqual(self.parse(bad), [])
        self.assertFalse(any("rebajas" in e["title"].casefold() for e in self.parse()))
        # The adapter is intentionally confined to Club Arenillo; it never
        # tries to scrape unrelated store or retail promotional articles.

    def test_official_image_must_come_from_matching_source_domain(self):
        html = FIXTURE.replace(
            "<article>", '<meta property="og:image" content="https://cclasarenas.com/wp-content/uploads/2026/11/programa.jpg"><article>')
        records=self.parse(html)
        self.assertTrue(records)
        self.assertEqual(records[0]["image_status"],"official_remote")
        self.assertIn("/2026/11/programa.jpg", records[0]["image_url"])
        self.assertIn("programa navideño", records[0]["image_alt"])
        poisoned=html.replace("https://cclasarenas.com/wp-content/uploads",
                              "https://evil.example/wp-content/uploads")
        self.assertEqual(self.parse(poisoned)[0]["image_url"],"")
        unrelated=html.replace("/2026/11/programa.jpg","/2025/11/programa.jpg")
        self.assertEqual(self.parse(unrelated)[0]["image_url"],"")

    def test_no_stale_season_republication(self):
        self.assertIsNone(malls.season_for(dt.date(2027,2,1)))
        self.assertEqual(malls.season_for(dt.date(2027,1,3)),2026)
        self.assertEqual(malls.season_for(dt.date(2026,11,23)),2026)
        self.assertEqual(self.parse(today=dt.date(2027,1,5)),[])

    def test_coordinates_are_verified_venue_specific(self):
        place=coords.find("Las Palmas de Gran Canaria",malls.VENUE)
        self.assertTrue(place)
        self.assertAlmostEqual(place[0],28.12826,places=4)

    def test_daily_synchronizer_keeps_ingestion_isolated_and_source_audited(self):
        conn=sqlite3.connect(":memory:")
        conn.execute("""CREATE TABLE source_log(
          source TEXT PRIMARY KEY,checked_at TEXT,found INTEGER DEFAULT 0,
          added INTEGER DEFAULT 0,changed INTEGER DEFAULT 0,error TEXT)""")
        saved={}
        def upsert(_conn,event):
            key=(event["title"],event["start"][:10])
            previous=key in saved
            saved[key]=event
            return "unchanged" if previous else "added"
        fetch=lambda url:BeautifulSoup(FIXTURE,"html.parser")
        a=malls.synchronize(conn,"2026-11-23T09:00:00",dt.date(2026,11,23),upsert,fetch)
        self.assertEqual(a["added"],a["found"])
        self.assertEqual(a["error"],"")
        b=malls.synchronize(conn,"2026-11-24T09:00:00",dt.date(2026,11,24),upsert,fetch)
        self.assertEqual(b["added"],0)
        self.assertEqual(b["changed"],0)
        def fail(_):raise PermissionError("robots disallows")
        c=malls.synchronize(conn,"2026-11-25T09:00:00",dt.date(2026,11,25),upsert,fail)
        self.assertIn("PermissionError",c["error"])
        self.assertTrue(saved)
        conn.close()


    def test_eci_market_is_only_a_single_current_dated_access_free_event(self):
        html = """<main><h1>Eventos en El Corte Inglés José Mesa y López</h1>
        <h1>Mercado Navideño Las Palmas</h1>
        <p>Ubicación: Avda. José Mesa y López, 18</p><p>Horario: 12:00 - 23:00</p>
        <p>Acceso: Libre</p>
        <p>Del 20 de noviembre de 2026 al 5 de enero de 2027 podrás recorrer las casetas.</p></main>"""
        html=html.replace("</main>",'<img alt="Mercado Navideño Las Palmas" src="https://www.centroscomerciales.elcorteingles.es/centroscomerciales/uploads/events/navidad.jpg"></main>')
        soup=BeautifulSoup(html,"html.parser")
        row=malls.extract_eci_market(soup,dt.date(2026,11,23),2026)
        self.assertEqual(len(row),1)
        self.assertEqual(row[0]["free"],1)
        self.assertEqual(row[0]["price"],"Acceso libre")
        self.assertEqual(row[0]["image_status"],"official_remote")
        self.assertIn("/uploads/events/navidad.jpg",row[0]["image_url"])
        self.assertIn("Cierra el 25 de diciembre",row[0]["details"])
        self.assertEqual(malls.extract_eci_market(soup,dt.date(2027,1,6),2026),[])
        self.assertEqual(malls.extract_eci_market(soup,dt.date(2026,11,23),2025),[])
        without_free=html.replace("Acceso: Libre","Acceso: Por determinar")
        self.assertEqual(malls.extract_eci_market(without_free,dt.date(2026,11,23),2026),[])


    def test_eci_shows_create_one_entry_per_actual_day_and_activity(self):
        html = """<main><h1>Una Navidad llena de magia, risas y diversión para toda la familia</h1>
        <p>Fecha: Del 4 de diciembre al 30 de diciembre</p>
        <p>Horario: 18:00 - 19:00</p><p>Acceso: Libre</p>
        <p>PROGRAMACIÓN DE DICIEMBRE</p>
        <ul><li>🤡 Viernes, 4 de diciembre: Payaso Che Pedro.</li>
        <li>🎩 Sábado, 5 de diciembre: Mago Aníbal.</li>
        <li>🎤 Martes, 15 de diciembre: Coros escolares.</li>
        <li>🎭 Jueves, 6 de diciembre: Fecha incoherente.</li>
        <li>🤡 Viernes, 4 de diciembre: Payaso Che Pedro.</li></ul>
        <img alt="Una Navidad llena de magia, risas y diversión para toda la familia"
        src="https://www.centroscomerciales.elcorteingles.es/centroscomerciales/uploads/events/eci-eventosinfantiles.jpg">
        </main>"""
        soup=BeautifulSoup(html,"html.parser")
        entries=malls.extract_eci_shows(soup,dt.date(2026,11,23),2026,verified_market=True)
        self.assertEqual(len(entries),3)
        self.assertEqual([e["start"] for e in entries],
                         ["2026-12-04T18:00:00","2026-12-05T18:00:00","2026-12-15T18:00:00"])
        self.assertTrue(all(e["end"].endswith("T19:00:00") for e in entries))
        self.assertTrue(all(e["free"] == 1 and e["price"] == "Entrada libre" for e in entries))
        self.assertTrue(all(e["image_status"] == "official_remote" for e in entries))
        self.assertTrue(all(e["source_url"] == malls.ECI_SHOWS_URL for e in entries))
        self.assertEqual(entries[2]["category"], "musica")
        self.assertEqual(malls.extract_eci_shows(soup,dt.date(2026,11,23),2026,False),[])
        self.assertEqual(malls.extract_eci_shows(soup,dt.date(2026,11,23),2025,True),[])
        self.assertEqual(malls.extract_eci_shows(soup,dt.date(2027,1,7),2026,True),[])
        self.assertEqual(malls.extract_eci_shows(
            BeautifulSoup(html.replace("Acceso: Libre","Acceso: consultar"),"html.parser"),
            dt.date(2026,11,23),2026,True),[])

    def test_eci_show_synchronization_is_isolated_from_market_source(self):
        conn=sqlite3.connect(":memory:")
        conn.execute("""CREATE TABLE source_log(source TEXT PRIMARY KEY,
           checked_at TEXT,found INTEGER,added INTEGER,changed INTEGER,error TEXT)""")
        market_html="""<main><h1>Mercado Navideño Las Palmas</h1><p>Ubicación: Avda. José Mesa y López, 18</p>
        <p>Horario: 12:00 - 23:00</p><p>Acceso: Libre</p>
        <p>Del 20 de noviembre de 2026 al 5 de enero de 2027</p></main>"""
        show_html="""<main><h1>Una Navidad llena de magia, risas y diversión para toda la familia</h1>
        <p>Del 4 de diciembre al 30 de diciembre</p><p>Horario: 18:00 - 19:00</p>
        <p>Acceso: Libre</p><p>PROGRAMACIÓN DE DICIEMBRE</p>
        <ul><li>Viernes, 4 de diciembre: Payaso Che Pedro.</li></ul></main>"""
        entries={}
        def fetch(url):
            if url == malls.ECI_URL:return BeautifulSoup(market_html,"html.parser")
            if url == malls.ECI_SHOWS_URL:return BeautifulSoup(show_html,"html.parser")
            raise AssertionError("Unapproved source")
        def upsert(_conn,row):
            key=(row["title"],row["start"])
            was=key in entries
            entries[key]=row
            return "unchanged" if was else "added"
        result=malls.synchronize_eci_shows(
            conn,"2026-11-23T16:00:00",dt.date(2026,11,23),upsert,fetch)
        self.assertEqual(result["found"],1)
        self.assertEqual(result["added"],1)
        self.assertEqual(result["error"],"")
        again=malls.synchronize_eci_shows(
            conn,"2026-11-24T16:00:00",dt.date(2026,11,24),upsert,fetch)
        self.assertEqual(again["added"],0)
        self.assertEqual(again["found"],1)
        self.assertEqual(len(entries),1)
        conn.close()


    def test_eci_market_changed_official_heading_and_time_separator(self):
        html = """<main><h1>Mercado de Navidad de Mesa y López</h1>
        <p>Ubicación: Avda. José Mesa y López 18</p>
        <p>Horario: 12:00 a 23:00</p><p>Acceso: Libre</p>
        <p>Del 20 de noviembre de 2026 al 5 de enero de 2027</p></main>"""
        soup = BeautifulSoup(html,"html.parser")
        self.assertEqual(len(malls.extract_eci_market(soup,dt.date(2026,12,12),2026)),1)
        self.assertEqual(malls.extract_eci_market(soup,dt.date(2027,12,12),2027),[])
        self.assertEqual(malls.extract_eci_market(BeautifulSoup(html.replace("Mesa y López","Otro centro"),"html.parser"),dt.date(2026,12,12),2026),[])

if __name__=="__main__":
    unittest.main()
