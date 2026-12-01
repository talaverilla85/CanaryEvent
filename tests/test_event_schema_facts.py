import json
import sqlite3
import sys
import unittest
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import event_schema_facts as mod

EVENT={"id":99999,"title":"La noche de las artes","start":"2026-12-05T20:00:00","municipality":"Ingenio","venue":"Teatro Federico García Lorca","source_url":"https://ingenio.es/events/la-noche-de-las-artes/","accuracy":"venue","details":"Una programación de música y teatro para el público. Las compañías presentan su trabajo y mantienen la agenda de actuaciones culturales con artistas invitados en el teatro municipal."}
NODE={"@type":"Event","name":EVENT["title"],"startDate":EVENT["start"]+"+00:00","endDate":"2026-12-05T21:30:00+00:00","location":{"@type":"Place","name":EVENT["venue"],"address":{"addressLocality":"Ingenio"}},"organizer":{"@type":"Organization","name":"Cultura Ingenio","url":"https://ingenio.es/"},"performer":{"@type":"Person","name":"Ana Artista"},"offers":{"@type":"Offer","price":"12.50","priceCurrency":"EUR","url":EVENT["source_url"]}}
def soup(**changes):
    return BeautifulSoup('<script type="application/ld+json">'+json.dumps({**NODE,**changes})+'</script>',"html.parser")
class EventFactsTests(unittest.TestCase):
    def test_exact_identity(self):
        facts=mod.exact_schema(EVENT,soup(),EVENT["source_url"])
        self.assertEqual(facts["price"],12.5)
        self.assertEqual(facts["end"],"2026-12-05T21:30:00")
        self.assertEqual(facts["organizer"][0]["name"],"Cultura Ingenio")
        self.assertEqual(facts["performer"][0]["name"],"Ana Artista")
        for bad in [{"name":"Otro concierto"},{"startDate":"2026-12-05T21:00:00"},{"location":{"name":"Otro teatro"}},{"eventStatus":"https://schema.org/EventCancelled"}]:
            self.assertEqual(mod.exact_schema(EVENT,soup(**bad),EVENT["source_url"]),{})
    def test_offers_and_hosts(self):
        for offer in [{"price":10,"priceCurrency":"GBP"},{"price":"10-20","priceCurrency":"EUR"}]:
            self.assertNotIn("price",mod.exact_schema(EVENT,soup(offers=offer),EVENT["source_url"]))
        self.assertNotIn("price",mod.exact_schema(EVENT,soup(offers={"price":0,"priceCurrency":"EUR"},isAccessibleForFree=False),EVENT["source_url"]))
        self.assertNotIn("organizer",mod.exact_schema(EVENT,soup(),"https://www.eventosgrancanaria.com/event/example"))
        self.assertFalse(mod.official_url("https://ingenio.es@evil.test/x"))
        self.assertFalse(mod.official_url("https://evil.test/tickets",ticket=True))
    def test_cache_safety_and_budget(self):
        conn=sqlite3.connect(":memory:")
        calls=[]
        def fetch(url):calls.append(url);return soup()
        e=dict(EVENT)
        r=mod.collect(conn,[e],"2026-12-01T08:00:00",fetch)
        self.assertEqual(r["matched"],1);self.assertEqual(len(calls),1)
        self.assertEqual(e["schema_facts"]["id"],EVENT["id"])
        e=dict(EVENT)
        r=mod.collect(conn,[e],"2026-12-02T08:00:00",fetch)
        self.assertEqual(r["cached"],1);self.assertEqual(len(calls),1)
        changed={**EVENT,"start":"2026-12-05T21:00:00"}
        mod.collect(conn,[changed],"2026-12-02T08:00:00",fetch)
        self.assertNotIn("schema_facts",changed)
        another={**EVENT,"id":88888}
        r=mod.collect(conn,[another],"2026-12-02T08:00:00",fetch,max_requests=0)
        self.assertEqual(r["requests"],0);self.assertNotIn("schema_facts",another)
