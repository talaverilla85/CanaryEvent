"""Official Alisios WordPress source: schema, seasons, quality and image gates."""
from __future__ import annotations

import datetime as dt
import sqlite3
import requests
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import alisios_official as alisios
import verified_venue_coordinates

DATE = dt.date(2026, 11, 30)
PROGRAMME = """<div>
 <p>Esta Navidad, una agenda repleta de planes para toda la familia.</p>
 <img src="https://www.vivealisios.com/wp-content/uploads/2026/11/campananavidad900x600.jpg">
 <p>Casa de Papá Noel:</p><ul><li>De lunes a jueves: de 17:00h a 19:00h</li></ul>
 <p>Súbete al Tren de Navidad:</p><ul><li>De lunes a viernes de 17:00 a 21:00 h</li></ul>
 <p>Talleres navideños:</p><ul><li>Martes 8 no habrá actividad</li></ul>
 <p>Mercadillo de Navidad:</p><p>Del 1 de diciembre al 5 de enero</p>
 <p>Coros de colegios: 🎶</p>
 <ul>
  <li>Concierto del colegio Hispano Inglés: martes 15 de diciembre a las 18:00h</li>
  <li>Coro del Liceo Francés: miércoles 16 de diciembre a las 19:00h</li>
 </ul>
 <p>Concierto de Tuba Christmas: 🎼</p>
 <ul><li>29 de diciembre de 13:00h a 14:00h</li></ul>
 <p>Visita de sus majestades, los Reyes Magos de Oriente:</p>
 <ul><li>Sábado 2, domingo 3 y lunes 4 de enero: de 11:30h a 14:00h y de 16:30h a 20:30h</li>
  <li>Martes 5 de enero: de 11:30h a 14:00h</li></ul>
</div>"""
def post(id=24203, text=PROGRAMME, date="2026-11-25T13:57:01",
         categories=(105,107), link="https://www.vivealisios.com/la-magia-esta-en-el-aire/",
         title="La Magia Está en el Aire"):
    return {"id":id,"date":date,"categories":list(categories),
            "status":"publish","link":link,
            "title":{"rendered":title},"content":{"rendered":text}}

class AlisiosExtractorTest(unittest.TestCase):
    def extract(self, data=None, today=DATE):
        return alisios.extract_posts([post()] if data is None else data,today)

    def test_exact_fully_dated_programme_and_two_separate_sessions(self):
        rows=self.extract()
        self.assertEqual(len(rows),7)
        self.assertEqual(
            [x["start"] for x in rows],[
                "2026-12-15T18:00:00","2026-12-16T19:00:00",
                "2026-12-29T13:00:00",
                "2027-01-02T11:30:00","2027-01-03T11:30:00",
                "2027-01-04T11:30:00","2027-01-05T11:30:00"])
        self.assertEqual(rows[2]["end"],"2026-12-29T14:00:00")
        self.assertEqual(rows[3]["end"],"2027-01-02T20:30:00")
        self.assertIn("Horario anunciado: 11:30–14:00, 16:30–20:30",rows[3]["details"])
        self.assertNotIn("16:30–20:30",rows[-1]["details"])
        self.assertEqual(rows[-1]["end"],"2027-01-05T14:00:00")
        self.assertTrue(all(x["venue"]==alisios.VENUE for x in rows))
        self.assertTrue(all(x["source_name"]==alisios.NAME for x in rows))
        self.assertTrue(all(len(x["details"])>=145 for x in rows))
        self.assertTrue(all(x["free"] is None for x in rows))
        self.assertTrue(all(x["price"]=="" for x in rows))
        self.assertEqual(
            {x["title"] for x in rows},
            {"Concierto del colegio Hispano Inglés · Navidad en Alisios",
             "Coro del Liceo Francés · Navidad en Alisios",
             "Concierto Tuba Christmas · Navidad en Alisios",
             "Visita de los Reyes Magos · Navidad en Alisios"})

    def test_remote_official_photo_and_original_source_per_record(self):
        rows=self.extract()
        self.assertTrue(all(x["image_status"]=="official_remote" for x in rows))
        self.assertTrue(all(x["source_url"]==post()["link"] for x in rows))
        self.assertTrue(all(x["image_origin"]==x["source_url"] for x in rows))
        self.assertEqual(rows[0]["image_url"],
            "https://www.vivealisios.com/wp-content/uploads/2026/11/campananavidad900x600.jpg")
        self.assertEqual(alisios.safe_url("https://evil.example/a.jpg",image=True),"")
        self.assertEqual(alisios.safe_url("https://www.vivealisios.com/admin.jpg",image=True),"")
        self.assertEqual(alisios.safe_url("https://www.vivealisios.com/wp-content/uploads/safe.svg",image=True),"")
        self.assertEqual(alisios.safe_url("http://www.vivealisios.com/wp-content/uploads/safe.jpg",image=True),"")
        self.assertEqual(alisios.safe_url("https://www.vivealisios.com/wp-content/uploads/safe.jpg?redirect=evil",image=True),"")

    def test_no_invented_recurring_dates_shopping_or_sweepstakes(self):
        self.assertFalse(any("Tren" in x["title"] or "Taller" in x["title"] or
             "Mercadillo" in x["title"] or "Casa" in x["title"]
             for x in self.extract()))
        commercial=post(id=24106,title="Suerte para ti, ilusión para ellos",
            text="<p>Participa en este sorteo de un décimo de Navidad en Instagram.</p>")
        hours=post(id=24065,title="Este diciembre abrimos los domingos",
            text="<p>Domingos 6, 13, 20, 27 de diciembre: apertura comercial</p>")
        self.assertEqual(self.extract([commercial,hours]),[])

    def test_publication_date_anchor_and_weekday_validation(self):
        self.assertEqual(len(self.extract([post(date="2025-11-25T13:57:01")])),0)
        self.assertEqual(len(self.extract([post(date="2027-11-25T13:57:01")],today=dt.date(2027,11,30))),1)
        # 2027 weekdays differ from the 2026 original: only undated Tuba weekday is unknowable.
        typo=PROGRAMME.replace("martes 15 de diciembre","lunes 15 de diciembre")
        data=self.extract([post(text=typo)])
        self.assertFalse(any("Hispano" in x["title"] for x in data))
        self.assertEqual(len(data),6)
        no_time=PROGRAMME.replace("29 de diciembre de 13:00h a 14:00h","29 de diciembre, hora pendiente")
        self.assertFalse(any("Tuba" in x["title"] for x in self.extract([post(text=no_time)])))
        self.assertEqual(self.extract(today=dt.date(2027,1,6)),[])

    def test_article_validation_malicious_and_unrelated_paths(self):
        self.assertEqual(self.extract([post(categories=(1,))]),[])
        self.assertEqual(self.extract([post(link="https://not-vivealisios.com/fake/")]),[])
        self.assertEqual(self.extract([post(title="Hacked by CoupDeGrace")]),[])
        self.assertEqual(self.extract([post(date="invalid")]),[])
        with self.assertRaises(ValueError):
            alisios.extract_posts({"posts":[post()]},DATE)

    def test_venue_geolocation_exact_match(self):
        lat,lon,accuracy=verified_venue_coordinates.resolve(
            "Las Palmas de Gran Canaria",alisios.VENUE,
            {"Las Palmas de Gran Canaria":(28.124,-15.436)})
        self.assertEqual(accuracy,"venue")
        self.assertAlmostEqual(lat,28.09496,places=5)
        self.assertAlmostEqual(lon,-15.47568,places=5)

    def test_audited_snapshot_exactly_matches_verified_original_and_expires(self):
        official = self.extract()
        frozen = alisios.verified_2026_snapshot(DATE)
        self.assertEqual(len(frozen), 7)
        for live, cached in zip(official, frozen):
            self.assertEqual((live["title"], live["start"], live["end"],
                              live["image_url"], live["source_url"]),
                             (cached["title"], cached["start"], cached["end"],
                              cached["image_url"], cached["source_url"]))
        self.assertEqual(alisios.verified_2026_snapshot(dt.date(2027,1,6)), [])
        self.assertEqual(alisios.verified_2026_snapshot(dt.date(2027,12,1)), [])
        self.assertEqual(len(alisios.verified_2026_snapshot(dt.date(2027,1,3))),3)

    def test_403_uses_verified_snapshot_no_robot_bypass_or_unsupported_season(self):
        conn=sqlite3.connect(":memory:")
        conn.execute("""CREATE TABLE source_log(source TEXT PRIMARY KEY,checked_at TEXT,
            found INTEGER,added INTEGER,changed INTEGER,error TEXT)""")
        def forbidden(_url):
            response=requests.Response()
            response.status_code=403
            response.url=alisios.POSTS_URL
            raise requests.exceptions.HTTPError(
                "403 Client Error: Forbidden for url: "+alisios.POSTS_URL,
                response=response)
        rows=[]
        result=alisios.synchronize(conn,"2026-11-30T22:10:00",DATE,
            upsert=lambda _c,event:(rows.append(event) or "added"),
            fetch_json=forbidden)
        self.assertEqual(result["mode"],"verified_2026_snapshot")
        self.assertEqual(result["articles_checked"],0)
        self.assertEqual(result["found"],7)
        self.assertEqual(result["added"],7)
        self.assertIn("HTTP 403",result["error"])
        self.assertEqual(len(rows),7)
        self.assertTrue(all(x["source_url"]==alisios.VERIFIED_2026_SOURCE for x in rows))
        self.assertTrue(all(x["image_url"]==alisios.VERIFIED_2026_IMAGE for x in rows))
        self.assertIn("HTTP 403",conn.execute("SELECT error FROM source_log").fetchone()[0])
        future=alisios.synchronize(conn,"2027-12-01T22:10:00",dt.date(2027,12,1),
            upsert=lambda _c,event:self.fail("Must not reuse prior Christmas"),
            fetch_json=forbidden)
        self.assertEqual(future["found"],0)
        conn.close()

    def test_only_http403_uses_snapshot_other_failures_remain_closed(self):
        conn=sqlite3.connect(":memory:")
        conn.execute("""CREATE TABLE source_log(source TEXT PRIMARY KEY,checked_at TEXT,
            found INTEGER,added INTEGER,changed INTEGER,error TEXT)""")
        def forbidden_other(_url):
            response=requests.Response()
            response.status_code=429
            response.url=alisios.POSTS_URL
            raise requests.exceptions.HTTPError("429 Too Many Requests",response=response)
        rows=[]
        result=alisios.synchronize(conn,"2026-11-30T22:10:00",DATE,
            upsert=lambda _c,event:(rows.append(event) or "added"),
            fetch_json=forbidden_other)
        self.assertEqual(result["found"],0)
        self.assertEqual(rows,[])
        self.assertIn("HTTPError",result["error"])
        self.assertEqual(result["mode"],"live_api")
        conn.close()

    def test_daily_upsert_and_audit_are_isolated(self):
        conn=sqlite3.connect(":memory:")
        conn.execute("""CREATE TABLE source_log(source TEXT PRIMARY KEY,checked_at TEXT,
           found INTEGER,added INTEGER,changed INTEGER,error TEXT)""")
        calls=[]
        result=alisios.synchronize(
            conn,"2026-11-30T21:00:00",DATE,
            upsert=lambda _conn,event:(calls.append(event) or "added"),
            fetch_json=lambda url:[post()])
        self.assertEqual(result["articles_checked"],1)
        self.assertEqual(result["found"],7)
        self.assertEqual(result["added"],7)
        self.assertEqual(result["error"],"")
        self.assertEqual(len(calls),7)
        def blocked(_):raise PermissionError("robots disallows this URL")
        failed=alisios.synchronize(conn,"2026-11-30T21:05:00",DATE,
            upsert=lambda c,e:self.fail("must not publish on error"),
            fetch_json=blocked)
        self.assertEqual(failed["found"],0)
        self.assertIn("PermissionError",failed["error"])
        self.assertEqual(conn.execute("SELECT found,error FROM source_log").fetchone()[0],0)
        conn.close()

if __name__=="__main__":
    unittest.main()
