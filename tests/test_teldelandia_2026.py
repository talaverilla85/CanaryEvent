import datetime as dt
import json
import sqlite3
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import sync_events as sync
import teldelandia_2026 as telde
import venue_quality

class TeldelandiaTest(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:")
        self.conn.row_factory=sqlite3.Row
        sync.init(self.conn)
        self.now="2026-12-05T12:00:00+00:00"
        self.today=dt.date(2026,12,5)
    def tearDown(self):
        self.conn.close()
    def event(self,title,start,**kwargs):
        record=dict(title=title,start=start,end=None,municipality="Telde",
                    venue="Teatro Municipal Juan Ramón Jiménez",category="musica",free=None,
                    price="",details="Información previa",source_name="Fuente original",
                    source_url="https://example.org/programa",status="approved")
        record.update(kwargs)
        sync.upsert(self.conn,record)
        return self.conn.execute("SELECT id FROM events ORDER BY id DESC").fetchone()[0]
    def run_sync(self,**kwargs):
        return telde.synchronize(self.conn,self.now,self.today,upsert=sync.upsert,**kwargs)
    def test_complete_upcoming_and_idempotent(self):
        first=self.run_sync()
        self.assertEqual(first["added"],43)
        self.assertEqual(first["pending_schedule"],14)
        rows=[dict(r) for r in self.conn.execute("SELECT * FROM events")]
        self.assertTrue(all(venue_quality.named_venue(r) for r in rows))
        self.assertTrue(all(r["image_status"]=="official_remote" for r in rows))
        self.assertTrue(all(r["start"][11:16]!="00:00" for r in rows))
        self.assertEqual(len([r for r in rows if r["title"]=="Papá Noel en San Gregorio"]),3)
        second=self.run_sync()
        self.assertEqual(second["added"]+second["changed"],0)
    def test_stable_ids_and_duplicate_withholding(self):
        first=self.event("CORAZÓN VALIENTE","2026-12-20T12:00:00",end="2026-12-20T13:00:00")
        duplicate=self.event("CORAZÓN VALIENTE - TELDE","2026-12-20T12:00:00")
        other=self.event("CORAZÓN VALIENTE - TELDE","2026-12-20T18:00:00",source_url="https://www.eventosgrancanaria.com/event/E-20261220-9999/otro")
        result=self.run_sync()
        self.assertIn(duplicate,result["excluded_ids"])
        self.assertNotIn(other,result["excluded_ids"])
        record=self.conn.execute("SELECT * FROM events WHERE id=?",(first,)).fetchone()
        self.assertEqual(record["end"],"2026-12-20T13:00:00")
        self.assertIn("Teldelandia",record["details"])
        self.assertEqual(record["source_name"],"Fuente original")
    def test_cancelled_and_pdf_revision(self):
        existing=self.event("VIVAN LOS PAYASOS - TELDE","2026-12-13T18:00:00",status="cancelled")
        revised=self.run_sync(fetch_pdf=lambda _: b"%PDF-1.4 revised")
        self.assertIn("ha cambiado",revised["error"])
        self.assertEqual(revised["added"],0)
        self.run_sync()
        self.assertEqual(self.conn.execute("SELECT status FROM events WHERE id=?",(existing,)).fetchone()[0],"cancelled")
        self.assertEqual(self.conn.execute("SELECT count(*) FROM events WHERE title LIKE '%PAYASOS%'").fetchone()[0],1)
    def test_expiration(self):
        self.today=dt.date(2027,1,12)
        self.assertEqual(self.run_sync()["added"],0)
