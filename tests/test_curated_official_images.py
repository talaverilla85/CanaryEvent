"""Keep D’Parranda event artwork tied to the correct official source."""
from __future__ import annotations
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import curated_official_images as media


class OfficialEventImageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads((ROOT / "data/official_event_images.json").read_text(encoding="utf-8"))
        cls.events = json.loads((ROOT / "public/events.json").read_text(encoding="utf-8"))["events"]

    def test_each_audited_image_has_whitelisted_source_and_stable_identity(self):
        ids = set()
        for item in self.dataset["items"]:
            self.assertTrue(media.validated(item), item["image_url"])
            self.assertNotIn(item["id"], ids, "Duplicate curated event media")
            ids.add(item["id"])
            self.assertEqual(item["image_status"], "official_remote")

    def test_covers_are_exactly_attached_to_the_original_event(self):
        # Curated artwork is a fallback, not an immutable snapshot of the
        # rolling public catalogue. An official ticket listing can later
        # supply its own image for the very same event (e.g. Parranda de Teror).
        for item in self.dataset["items"]:
            with self.subTest(event_id=item["id"]):
                identity = {key: item[key] for key in ("id", "title", "source_url")}
                candidate = dict(identity, image_url="")
                self.assertEqual(media.apply([candidate]), 1)
                for key in ("image_url", "image_alt", "image_origin", "image_status"):
                    self.assertEqual(candidate[key], item[key])
                for mismatch in (dict(id=-1), dict(title="Different event"),
                                 dict(source_url="https://example.org/other-event")):
                    bad = dict(identity, image_url="")
                    bad.update(mismatch)
                    self.assertEqual(media.apply([bad]), 0)
                    self.assertEqual(bad["image_url"], "")

    def test_public_images_remain_unchanged_when_an_official_source_supplies_artwork(self):
        by_id = {event["id"]: event for event in self.events}
        for item in self.dataset["items"]:
            event = by_id.get(item["id"])
            if event is None:
                continue  # Expired events disappear from the catalogue.
            with self.subTest(event_id=item["id"]):
                candidate = dict(event)
                same_listing = (item["title"], item["source_url"]) == (event["title"], event["source_url"])
                if event.get("image_url") or not same_listing:
                    self.assertEqual(media.apply([candidate]), 0)
                    self.assertEqual(candidate, event)
                else:
                    self.assertEqual(media.apply([candidate]), 1)
                    self.assertEqual(candidate["image_url"], item["image_url"])

    def test_verified_ticket_artwork_for_teror_is_not_replaced_by_curated_fallback(self):
        # Self-contained reproduction, even if the historical Teror entry
        # is eventually retired from the curated inventory.
        original = dict(id=567, title="CONCIERTO NAVIDAD LA PARRANDA DE TEROR",
                        source_url="https://teror.es/el-auditorio-de-teror-presenta-la-programacion-para-el-proximo-cuatrimestre/",
                        image_url="https://teror.es/wp-content/uploads/2026/10/19_parranda.jpg",
                        image_origin="Ayuntamiento de Teror", image_status="official_remote",
                        image_alt="CONCIERTO NAVIDAD LA PARRANDA DE TEROR")
        event = dict(id=567, title=original["title"], source_url=original["source_url"],
                     start="2026-12-18T20:30:00", municipality="Teror",
                     organizer_url="https://www.tureservaonline.es/es/events/concierto-navidad-la-parranda-de-teror",
                     image_url="https://www.tureservaonline.es/storage/6922/WhatsApp-Image-2025-08-26-at-18.46.21-(1).jpeg",
                     image_origin="TuReservaOnline", image_status="official_remote", image_alt=original["title"])
        before = dict(event)
        self.assertNotEqual(event["image_url"], original["image_url"])
        with tempfile.TemporaryDirectory() as tmp:
            audit = Path(tmp) / "official_event_images.json"
            audit.write_text(json.dumps({"items": [original]}), encoding="utf-8")
            self.assertTrue(media.validated(original))
            self.assertEqual(media.apply([event], path=audit), 0)
            self.assertEqual(event, before)
            missing = dict(event, image_url="")
            self.assertEqual(media.apply([missing], path=audit), 1)
            self.assertEqual(missing["image_url"], original["image_url"])

    def test_wont_override_a_different_source_or_official_image(self):
        original = self.dataset["items"][0]
        mock = dict(id=original["id"],title="An unrelated event",source_url=original["source_url"],image_url="")
        self.assertEqual(media.apply([mock]),0)
        self.assertEqual(mock["image_url"],"")
        mock2 = dict(id=original["id"],title=original["title"],source_url=original["source_url"],image_url="https://example.org/verified.jpg")
        self.assertEqual(media.apply([mock2]),0)
        self.assertEqual(mock2["image_url"],"https://example.org/verified.jpg")
        mock3 = dict(id=original["id"],title=original["title"],source_url=original["source_url"],image_url="")
        self.assertEqual(media.apply([mock3]),1)
        self.assertEqual(mock3["image_url"],original["image_url"])

    def test_cross_source_cabildo_media_requires_gridfs_and_event_evidence(self):
        item = next(i for i in self.dataset["items"] if i["id"] == 788)
        self.assertTrue(media.validated(item))
        self.assertFalse(media.validated(dict(item,image_url="https://www.eventosgrancanaria.com/logo.jpg")))
        self.assertFalse(media.validated(dict(item,image_origin="https://www.eventosgrancanaria.com/")))

    def test_production_media_requires_corresponding_evidence(self):
        item = next(i for i in self.dataset["items"] if i["id"] == 1133)
        self.assertTrue(media.validated(item))
        self.assertFalse(media.validated(dict(item,image_origin="https://www.labaldufateatre.com/")))

    def test_no_generic_site_social_image_appears_as_cover(self):
        for item in self.dataset["items"]:
            self.assertNotIn("/og-image.jpg",item["image_url"])
            self.assertNotIn("favicon",item["image_url"].lower())


if __name__ == "__main__":
    unittest.main()
