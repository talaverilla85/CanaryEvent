import datetime as dt
import sqlite3
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import seasonal_celebrations_verified as seasonal
import sync_events as sync
import venue_quality
import event_copy_quality

class SeasonalCelebrationsTests(unittest.TestCase):
    def test_confirmed_season_and_midnight_rollover(self):
        rows=seasonal.verified_rows(dt.date(2026,12,12))
        self.assertEqual(len(rows),6)
        self.assertEqual(len(venue_quality.split_verified(rows)[1]),0)
        self.assertTrue(all(r["source_url"].startswith("https://") and r["free"] is None for r in rows))
        fiesta=next(r for r in rows if "Santa Catalina" in r["title"])
        self.assertEqual(fiesta["end"],"2027-01-01T05:30:00")
        self.assertFalse(seasonal.verified_rows(dt.date(2027,12,12)))
        self.assertTrue(all(r["start"].startswith("2027") for r in seasonal.verified_rows(dt.date(2027,1,2))))
    def test_no_duplicate_and_no_revival_of_cancelled_record(self):
        with sqlite3.connect(":memory:") as conn:
            conn.row_factory=sqlite3.Row
            sync.init(conn)
            today=dt.date(2026,12,12)
            rows=seasonal.verified_rows(today)
            sync.upsert(conn,dict(rows[0],status="cancelled"))
            a=seasonal.synchronize(conn,sync.NOW,today,upsert=sync.upsert,dedup_key=sync.dedup_key)
            b=seasonal.synchronize(conn,sync.NOW,today,upsert=sync.upsert,dedup_key=sync.dedup_key)
            self.assertEqual(a["added"],5)
            self.assertEqual(b["added"],0)
            self.assertEqual(b["preserved"],6)
            self.assertEqual(conn.execute("SELECT status FROM events WHERE dedup_key=?",(sync.dedup_key(rows[0]),)).fetchone()[0],"cancelled")
    def test_december_expansion_verified_calendar_and_idempotence(self):
        today=dt.date(2026,12,21)
        rows=seasonal.verified_rows(today)
        self.assertEqual(len(rows),25)
        self.assertEqual(len(venue_quality.split_verified(rows)[1]),0)
        self.assertEqual(len({sync.dedup_key(r) for r in rows}),len(rows))
        self.assertEqual({r["municipality"] for r in rows},
                         {"Las Palmas de Gran Canaria","Gáldar","Santa Lucía de Tirajana",
                          "Teror","Arucas","Agüimes","Mogán"})
        free=[r for r in rows if r["free"]==1]
        self.assertEqual([r["title"] for r in free],["Guateque Familiar de Agüimes"])
        self.assertIn("aforo",free[0]["price"])
        self.assertTrue(all(r["free"] is None for r in rows if r not in free))
        arucas=[r for r in rows if r["title"]=="Mercadillo de Reyes de Arucas"]
        self.assertEqual([r["start"] for r in arucas],
                         ["2027-01-02T11:00:00","2027-01-03T11:00:00"])
        mogan=next(r for r in rows if r["title"]=="Fiesta de Fin de Año en Arguineguín")
        self.assertEqual(mogan["start"],"2027-01-01T00:30:00")
        self.assertFalse(seasonal.verified_rows(dt.date(2027,1,7)))
        self.assertTrue(all((r["end"] or r["start"])[:10]>="2027-01-02"
                            for r in seasonal.verified_rows(dt.date(2027,1,2))))
        with sqlite3.connect(":memory:") as conn:
            conn.row_factory=sqlite3.Row
            sync.init(conn)
            first=seasonal.synchronize(conn,sync.NOW,today,upsert=sync.upsert,dedup_key=sync.dedup_key)
            again=seasonal.synchronize(conn,sync.NOW,today,upsert=sync.upsert,dedup_key=sync.dedup_key)
            self.assertEqual(first["added"],25)
            self.assertEqual(again["added"],0)
            self.assertEqual(again["preserved"],25)

    def test_second_expansion_is_bounded_and_named(self):
        today=dt.date(2026,12,22)
        rows=seasonal.verified_rows(today)
        self.assertEqual(len(rows),47)
        self.assertEqual(len(venue_quality.split_verified(rows)[1]),0)
        self.assertEqual(len({sync.dedup_key(r) for r in rows}),47)
        self.assertTrue({"Gáldar","Ingenio","San Bartolomé de Tirajana","Santa María de Guía"} <= {r["municipality"] for r in rows})
        ingenio=next(r for r in rows if r["title"]=="XXII Fiesta de Fin de Año en Ingenio")
        self.assertEqual(ingenio["end"],"2027-01-01T06:00:00")
        self.assertEqual(len(seasonal.SECOND_EXPANSION),14)
        self.assertEqual(len(seasonal.THIRD_EXPANSION),8)
        san_mateo=[r for r in rows if r["municipality"]=="Vega de San Mateo"]
        self.assertEqual(len(san_mateo),5)
        self.assertTrue(all(r["source_name"].startswith("Nublo TV") and r["free"] is None for r in san_mateo))
        fiesta=next(r for r in rows if r["title"]=="Nochevieja anticipada en Valsequillo")
        self.assertEqual((fiesta["free"],fiesta["price"]),(1,"Gratis"))
        with sqlite3.connect(":memory:") as conn:
            conn.row_factory=sqlite3.Row
            sync.init(conn)
            self.assertEqual(seasonal.synchronize(conn,sync.NOW,today,upsert=sync.upsert,dedup_key=sync.dedup_key)["added"],47)
            self.assertEqual(seasonal.synchronize(conn,sync.NOW,today,upsert=sync.upsert,dedup_key=sync.dedup_key)["added"],0)

    def test_santa_brigida_verified_admission_and_conflicting_time(self):
        original={"source_url":event_copy_quality.BAILE_SOURCE,
                  "source_name":"Ayuntamiento de Santa Brígida · agenda de eventos",
                  "start":"2026-12-30T17:00:00","end":"2026-12-30T22:00:00",
                  "free":None,"price":"","details":""}
        corrected=event_copy_quality.normalize_event(original)
        self.assertEqual(corrected["free"],1)
        self.assertEqual(corrected["start"],"2026-12-30T18:00:00")
        self.assertIn("17:00",corrected["details"])
        self.assertIn("socios",corrected["details"])
        self.assertIn("aforo",corrected["price"])
        later=event_copy_quality.normalize_event(dict(original,start="2027-12-30T17:00:00"))
        self.assertIsNone(later["free"])
        self.assertEqual(later["start"],"2027-12-30T17:00:00")

    def test_sbt_parque_del_sur_full_remaining_programme(self):
        rows=[r for r in seasonal.verified_rows(dt.date(2026,12,26))
              if r["source_url"].startswith(seasonal.SBT_PARK_PROGRAMME)]
        self.assertEqual(len(rows),37)
        self.assertEqual(len({sync.dedup_key(r) for r in rows}),37)
        self.assertEqual(len(venue_quality.split_verified(rows)[1]),0)
        self.assertTrue(all(r["free"] is None and r["price"]=="" for r in rows))
        counts={d:sum(r["start"].startswith(d) for r in rows) for d in
                ("2026-12-26","2026-12-27","2026-12-28","2026-12-29","2026-12-30","2027-01-02","2027-01-03")}
        self.assertEqual(list(counts.values()),[5,7,4,4,4,6,7])
        today={r["title"]:r["start"] for r in rows if r["start"].startswith("2026-12-26")}
        self.assertEqual(today["Aníbal el Mago: Regalos con Magia"],"2026-12-26T18:00:00")
        self.assertEqual(today["Las Fantásticas Aventuras de los Hermanos Grimm"],"2026-12-26T19:00:00")
        self.assertEqual(today["Pasacalles «Cascanueces»"],"2026-12-26T17:30:00")
        self.assertTrue(all(r["start"][:10] not in ("2026-12-31","2027-01-01") for r in rows))
        later=[r for r in seasonal.verified_rows(dt.date(2027,1,3)) if r["source_url"].startswith(seasonal.SBT_PARK_PROGRAMME)]
        self.assertEqual(len(later),7)
        self.assertTrue(all(r["start"].startswith("2027-01-03") for r in later))

    def test_sbt_market_final_dates_preserve_import_identity(self):
        old={"title":"Mercado navideño Navidades del Mundo · Parque Sur",
             "municipality":"San Bartolomé de Tirajana","start":"2026-12-06","end":"2027-01-04",
             "source_url":"https://www.maspalomas.com/images/stories/documents/TablonAnuncios/Anuncios/2026/20261105_ANUNCIO_DEFINITIVO_BASES_MERCADO_NAVIDE%C3%91O.PDF",
             "details":"Calendario preliminar"}
        corrected=event_copy_quality.normalize_event(old)
        self.assertEqual((corrected["start"],corrected["end"]),("2026-12-19","2027-01-03"))
        self.assertTrue(corrected["source_url"].startswith(seasonal.SBT_PARK_PROGRAMME))
        self.assertEqual(event_copy_quality.normalize_event(corrected),corrected)
        self.assertEqual(old["start"],"2026-12-06")

if __name__=="__main__":unittest.main()
