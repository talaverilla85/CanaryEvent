import datetime as dt
import json
import sqlite3
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import alboroto_agenda as a
import verified_venue_coordinates as coords

TODAY=dt.date(2026,12,23)
URL=a.KNOWN_URL
NEW_URL=URL.replace("31946-linkoln-park-tributo-a-linkin-park","31947-un-concierto-nuevo")
def fixture(identity=31946, slug="31946-linkoln-park-tributo-a-linkin-park",
            title="Linkoln Park (Tributo a Linkin Park)", start="2027-01-16 19:00:00",
            end="2027-01-16 22:30:00", site_name="alboroto-en-vivo-las-palmas",
            cancel=False, price=19):
    # Minimal equivalent of official Nuxt indexed SSR event data.
    data=[]
    def add(v):
        data.append(v)
        return len(data)-1
    site=add({"name":add("Alboroto en Vivo"),"uniqueName":add(site_name),
              "timezone":add("Atlantic/Canary"),"address":add("C. Remedios, 10, Las Palmas de Gran Canaria")})
    product=add({"priceNumber":add(price),"productType":add("PRODUCT"),
                 "spented":add(False),"needCode":add(False)})
    event={"idEvent":add(identity),"uniqueName":add(slug),"name":add(title),
           "eventDateInit":add(start),"eventDateEnd":add(end),
           "site":site,"appProducts":add([product]),
           "isCancelled":add(cancel),"description":add("Los menores de 18 años deben acceder acompañados"),
           "fullImage":add(a.KNOWN_IMAGE)}
    add(event)
    return '<script type="application/json" id="__NUXT_DATA__">'+json.dumps(data,ensure_ascii=False)+'</script>'

class AlborotoTests(unittest.TestCase):
    def test_discovery_only_concerts_and_dedup(self):
        html=f'<a href="{URL}?theme=dark"></a><a href="{URL}"></a><a href="{NEW_URL}"></a>'
        html+='<a href="https://open.nyxell.com/city/discotecas/site/alboroto-laspalmas/event/1-party">Noche</a>'
        html+='<a href="https://evil.example/site/alboroto-en-vivo-las-palmas/event/31946-linkoln-park">x</a>'
        self.assertEqual(a.discover(html),[URL,NEW_URL])
        self.assertEqual(a.event_id(URL),31946)
    def test_linkoln_verified_details_and_no_guess_at_end_time(self):
        row=a.extract_event(fixture(),URL,TODAY)
        self.assertEqual(row["start"],"2027-01-16T19:00:00")
        self.assertIsNone(row["end"])
        self.assertEqual(row["venue"],a.VENUE)
        self.assertEqual(row["free"],0)
        self.assertEqual(row["price"],"19 €")
        self.assertIn("Apertura de puertas",row["details"])
        self.assertIn("menores de 18",row["details"])
        self.assertIn("Minutes to Midnight",row["details"])
        self.assertGreater(len(row["details"]),145)
        self.assertEqual(row["image_url"],a.KNOWN_IMAGE)
        self.assertEqual(coords.resolve(a.MUNICIPALITY,a.VENUE,{a.MUNICIPALITY:(28,-15)})[2],"venue")
    def test_future_event_is_not_hardcoded(self):
        row=a.extract_event(fixture(identity=31947,slug="31947-un-concierto-nuevo",title="Un concierto nuevo",
                                    start="2027-03-05 21:00:00",end="2027-03-06 01:00:00",price=25),NEW_URL,TODAY)
        self.assertEqual(row["start"],"2027-03-05T21:00:00")
        self.assertEqual(row["end"],"2027-03-06T01:00:00")
        self.assertEqual(row["price"],"25 €")
        self.assertEqual(row["image_url"],"")  # Wrong event's image refused.
    def test_reject_other_venue_cancelled_expired_and_unknown_price(self):
        with self.assertRaises(ValueError):
            a.extract_event(fixture(site_name="other-site"),URL,TODAY)
        self.assertIsNone(a.extract_event(fixture(cancel=True),URL,TODAY))
        self.assertIsNone(a.extract_event(fixture(),URL,dt.date(2027,1,17)))
        self.assertIsNone(a.extract_event(fixture(price=0),URL,TODAY)["free"])
        self.assertIsNone(a.verified_snapshot(dt.date(2026,12,26)))
    def test_live_collection_and_fail_safe(self):
        def fetch(url):
            return '<a href="'+URL+'"></a>' if url==a.HOME else fixture()
        rows,errors,mode=a.collect(TODAY,fetch)
        self.assertEqual(len(rows),1)
        self.assertFalse(errors)
        self.assertEqual(mode,"live")
        def unavailable(url):
            if url==a.HOME:return '<a href="'+URL+'"></a>'
            raise TimeoutError("temporary")
        rows,errors,mode=a.collect(TODAY,unavailable)
        self.assertEqual(len(rows),1)
        self.assertEqual(mode,"reviewed_snapshot_after_network_error")
        self.assertTrue(errors)
        self.assertEqual(a.collect(dt.date(2026,12,26),unavailable)[0],[])
        def denied(url):
            if url==a.HOME:return '<a href="'+URL+'"></a>'
            raise PermissionError("robots disallows")
        self.assertFalse(a.collect(TODAY,denied)[0])
    def test_sync_stable_identity_and_preserves_cancelled(self):
        import sync_events as sync
        with sqlite3.connect(":memory:") as conn:
            conn.row_factory=sqlite3.Row
            sync.init(conn)
            def fetch(url):
                return '<a href="'+URL+'"></a>' if url==a.HOME else fixture()
            first=a.synchronize(conn,sync.NOW,TODAY,get_html=fetch,upsert=sync.upsert,dedup_key=sync.dedup_key)
            again=a.synchronize(conn,sync.NOW,TODAY,get_html=fetch,upsert=sync.upsert,dedup_key=sync.dedup_key)
            self.assertEqual(first["added"],1)
            self.assertEqual(again["added"],0)
            row=conn.execute("SELECT id,dedup_key FROM events").fetchone()
            original=a.extract_event(fixture(),URL,TODAY)
            self.assertEqual(sync.dedup_key(original),sync.dedup_key(dict(original,start="2027-01-17T19:00:00",title="Cambio de título")))
            conn.execute("UPDATE events SET status='cancelled' WHERE id=?",(row["id"],))
            a.synchronize(conn,sync.NOW,TODAY,get_html=fetch,upsert=sync.upsert,dedup_key=sync.dedup_key)
            self.assertEqual(conn.execute("SELECT status FROM events WHERE id=?",(row["id"],)).fetchone()[0],"cancelled")

if __name__=="__main__":unittest.main()
