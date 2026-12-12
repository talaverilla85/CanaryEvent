import datetime as dt
import sqlite3
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import seasonal_celebrations_verified as seasonal
import sync_events as sync
import venue_quality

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
if __name__=="__main__":unittest.main()
