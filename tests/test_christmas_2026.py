import datetime as dt
import hashlib
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import christmas_markets_verified as markets
import lpa_districts as districts
import official_culture_calendars as cult
import venue_quality
import program_quality

DAY=dt.date(2026,12,1)
PROGRAM="https://lpacultura.com/programs/navidad-2026-2027"
INAUG="https://lpacultura.com/events/acto-de-inauguracion-de-la-ciudad-de-la-navidad"

def soup(html):return BeautifulSoup(html,"html.parser")
def card(date,slug,title):
    return f'''<div class="show-event"><div class="name"><a href="https://lpacultura.com/events/{slug}">{title}</a></div><div class="mt-2"><div class="pl-2">{date}</div></div><div class="mt-1"><div class="pl-2">Plaza de Canarias</div></div><div class="mt-1"><div class="pl-2">Gratuito</div></div></div>'''
BOUNDS='''<div><span class="font-semibold">Fecha inicio:</span> 26-11-2026</div><div><span class="font-semibold">Fecha fin:</span> 06-01-2027</div>'''

class ChristmasTests(unittest.TestCase):
    def test_program_years_bilingual_and_weekday(self):
        page=soup(BOUNDS+card("Fri 04, Dec de 19:00 - 23:55","inauguration","Inauguración de Navidad")+card("Dom. 03, Ene. de 18:00 - 19:00","reyes","Visita Reyes Magos")+card("Mon 03, Jan de 18:00 - 19:00","bad-weekday","Incorrecto fecha")+card("Fri 04, Dec - Sun 06, Dec","range","No inferir serie"))
        bounds=cult.lpa_program_bounds(page)
        self.assertEqual(bounds,(dt.date(2026,11,26),dt.date(2027,1,6)))
        entries=cult.extract_lpa(page,DAY,lambda t:"familia",bounds=bounds)
        self.assertEqual([x['start'] for x in entries],["2026-12-04T19:00:00","2027-01-03T18:00:00"])
        self.assertEqual(entries[0]["end"],"2026-12-04T23:55:00")
        self.assertEqual(entries[0]["free"],1)

    def test_program_discovery_pdf_and_concert(self):
        pdf=b"%PDF-test"
        index=soup(f'<a href="{PROGRAM}">Navidad</a>')
        page=soup(BOUNDS+card("Fri 04, Dec de 19:00 - 23:55","acto-de-inauguracion-de-la-ciudad-de-la-navidad","Acto de inauguración de la Navidad")+f'<a href="{districts.PDF_URL}">Navidad en los distritos</a>')
        class Reader:
            def html(self,url,*a):
                return index if url==cult.LPA_INDEX else page if url==PROGRAM else soup('<li>20:30h - Maldita EGB</li>')
            def pdf(self,*a):return pdf
        with patch.object(districts,"PDF_SHA256",hashlib.sha256(pdf).hexdigest()):
            rows,stats=cult.collect_lpa(Reader(),DAY,lambda t:"ocio")
        self.assertEqual(len(rows),46)
        self.assertFalse(stats['error'])
        self.assertEqual(next(x for x in rows if 'Maldita EGB' in x['title'])['start'],"2026-12-04T20:30:00")
        rows,stats=cult.collect_lpa(Reader(),DAY,lambda t:"ocio")
        self.assertEqual(len(rows),2)
        self.assertIn("PDF cambió",stats['error'])

    def test_season_districts_and_markets_pass_gates(self):
        verified=districts.verified_rows(DAY)
        self.assertEqual(len(verified),44)
        self.assertEqual(len({(r['title'],r['start'][:10]) for r in verified}),44)
        self.assertFalse(districts.verified_rows(dt.date(2027,1,5)))
        entries=markets.verified_rows(DAY)
        self.assertEqual(len(entries),15)
        self.assertFalse(markets.verified_rows(dt.date(2027,1,6)))
        self.assertEqual(len(venue_quality.split_verified(verified+entries)[1]),0)
        self.assertEqual(len(program_quality.filter_public_plans(verified+entries,DAY)[1]),0)
        self.assertTrue(all('T00:00' not in e['start'] for e in entries))
        self.assertEqual(len([r for r in entries if 'Moya' in r['title']]),2)
        self.assertTrue(any(r['start']=="2026-12-13T10:00:00" and r['end']=="2026-12-13T14:00:00" for r in entries))
        self.assertFalse(any('Mesa y López' in r['title'] for r in entries))
        self.assertTrue(any(r['start']=="2026-12-01" and r['end']=="2027-01-05" for r in entries))

    def test_pdf_alias_uses_content_hash_not_url_spelling(self):
        pdf=b"%PDF-identical"
        alias=districts.PDF_URL.replace("https://lpacultura.com/","https://www.lpacultura.com/")
        index=soup(f'<a href="{PROGRAM}">Navidad</a>')
        page=soup(BOUNDS+f'<a href="{alias}">Navidad en los distritos</a>')
        class Reader:
            def html(self,url,*a):return index if url==cult.LPA_INDEX else page
            def pdf(self,*a):return pdf
        with patch.object(districts,"PDF_SHA256",hashlib.sha256(pdf).hexdigest()):
            rows,stats=cult.collect_lpa(Reader(),DAY,lambda t:"ocio")
        self.assertEqual(len(rows),44)
        self.assertFalse(stats["error"])
        rows,stats=cult.collect_lpa(Reader(),DAY,lambda t:"ocio")
        self.assertEqual(len(rows),0)
        self.assertIn("PDF cambió",stats["error"])

if __name__=="__main__":unittest.main()
