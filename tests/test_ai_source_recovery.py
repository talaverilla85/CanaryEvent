import datetime as dt
import json
from pathlib import Path
import sqlite3
import sys
import unittest
from unittest.mock import patch
from bs4 import BeautifulSoup

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ai_source_recovery as recovery
import sync_events as sync

DAY=dt.date(2026,12,1)
NOW='2026-12-01T10:00:00+00:00'
SOURCE='Ayuntamiento de Gáldar · agenda de Cultura'
URL='https://www.galdar.es/agenda/'
DETAIL='https://www.galdar.es/events/concierto-de-navidad/'
QUOTE='Concierto de Navidad 4 de diciembre de 2026 a las 20:30 h en el Centro Cultural Guaires.'
ITEM=dict(block_id=1,title='Concierto de Navidad',date='2026-12-04',time='20:30',venue='Centro Cultural Guaires',municipality='Gáldar',evidence=QUOTE)

def soup(html):return BeautifulSoup(html,'html.parser')

def html_fixture():return soup(f'<html><nav>Concierto falso</nav><main><article><a href="{DETAIL}">{QUOTE}</a></article></main></html>')

def model(*args):return {'diagnosis':'changed_structure','explanation':'Tarjeta de agenda modificada','events':[ITEM,dict(ITEM,time='21:30'),dict(ITEM,date='2027-12-04')]},{'input_tokens':500,'output_tokens':200}

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(':memory:');self.conn.row_factory=sqlite3.Row;sync.init(self.conn)
        self.map={SOURCE:(URL,'Gáldar')}
    def tearDown(self):self.conn.close()
    def run_recovery(self,results,**opts):
        options=dict(fetch_html=lambda u:html_fixture(),upsert=sync.upsert,places=sync.PLACES,categorize=sync.category,api_key='local-test-key',source_map=self.map)
        options.update(opts)
        return recovery.recover(self.conn,NOW,DAY,results,**options)
    def failure(self,error='No future structured events'):
        return [{'source':SOURCE,'found':0,'error':error}]
    def test_exact_quote_validation_and_independent_date_time(self):
        blocks=recovery.html_blocks(html_fixture(),URL)
        entry=recovery.validate(ITEM,blocks,SOURCE,'Gáldar',sync.PLACES,DAY,sync.category)
        self.assertEqual(entry['start'],'2026-12-04T20:30:00')
        self.assertEqual(entry['source_url'],DETAIL)
        self.assertIsNone(entry['free']);self.assertEqual(entry['price'],'')
        for change in (dict(date='2026-12-05'),dict(time='12:00'),dict(venue='Inventado'),dict(title='Un concierto'),dict(municipality='Telde'),dict(evidence='Noticias '+QUOTE)):
            self.assertIsNone(recovery.validate(dict(ITEM,**change),blocks,SOURCE,'Gáldar',sync.PLACES,DAY,sync.category),change)
        # A cancelled event or publication date must never become a card.
        for prefix in ('Cancelado ', 'Publicado el '):
            bad=prefix+QUOTE
            self.assertIsNone(recovery.validate(dict(ITEM,evidence=bad),[dict(id=1,text=bad,url=DETAIL)],SOURCE,'Gáldar',sync.PLACES,DAY,sync.category))
            self.assertIsNone(recovery.validate(ITEM,[dict(id=1,text=bad,url=DETAIL)],SOURCE,'Gáldar',sync.PLACES,DAY,sync.category))
    def test_failure_adds_verified_only_and_same_content_is_cached(self):
        with patch.object(recovery,'call_model',side_effect=model) as call:
            a=self.run_recovery(self.failure());b=self.run_recovery(self.failure())
        self.assertEqual(call.call_count,1)
        self.assertEqual(a['added'],1);self.assertEqual(a['sources'][0]['rejected'],2);self.assertEqual(b['added'],0);self.assertEqual(b['api_calls'],0)
        stored=self.conn.execute('SELECT title,source_name,source_url FROM events').fetchall()
        self.assertEqual([tuple(r) for r in stored],[('Concierto de Navidad',SOURCE,DETAIL)])
    def test_blocked_error_no_network_no_llm_and_no_key(self):
        with patch.object(recovery,'call_model') as call:
            a=self.run_recovery(self.failure('HTTP 403 on official feed'),fetch_html=lambda u:self.fail('blocked source fetched'))
            b=self.run_recovery(self.failure(),api_key='')
            c=self.run_recovery([dict(source=SOURCE,found=0,error='')])
        self.assertEqual(call.call_count,0);self.assertEqual(a['sources'][0]['status'],'access_unavailable_no_bypass');self.assertEqual(b['sources'][0]['status'],'api_key_not_configured');self.assertEqual(c['sources'],[])
    def test_fill_only_missing_fields_keep_old_correct_fact_and_cancelled(self):
        row=dict(title=ITEM['title'],start='2026-12-04',end=None,municipality='Gáldar',venue='Recinto por confirmar',category='musica',free=1,price='Gratis',details='Información previa',source_name=SOURCE,source_url=DETAIL,status='approved')
        sync.upsert(self.conn,row)
        with patch.object(recovery,'call_model',side_effect=model):a=self.run_recovery(self.failure())
        e=self.conn.execute('SELECT * FROM events').fetchone();self.assertEqual(a['changed'],1);self.assertEqual(e['start'],'2026-12-04T20:30:00');self.assertEqual(e['venue'],'Centro Cultural Guaires');self.assertEqual(e['price'],'Gratis');self.assertEqual(e['details'],'Información previa')
        self.conn.execute("UPDATE events SET status='cancelled'")
        with patch.object(recovery,'call_model',side_effect=model):b=self.run_recovery(self.failure())
        self.assertEqual(b['added'],0);self.assertEqual(b['changed'],0);self.assertEqual(self.conn.execute('SELECT status FROM events').fetchone()[0],'cancelled')
    def test_wp_posts_keep_real_links_and_ignore_untrusted(self):
        data=[dict(title={'rendered':'Concierto de Navidad'},content={'rendered':'<p>4 de diciembre de 2026 a las 20:30 h en el Centro Cultural Guaires.</p>'},link=DETAIL,status='publish'),dict(title={'rendered':'Malicioso'},content={'rendered':QUOTE},link='https://evil.example/agenda',status='publish')]
        b=recovery.wp_blocks(data,URL)
        self.assertEqual(len(b),1);self.assertEqual(b[0]['url'],DETAIL)
        self.assertEqual(b[0]['text'],QUOTE)
    def test_only_event_pdf_links_not_administrative_manuals(self):
        doc=soup('<main><a href="/2019/Manual-de-Carga-de-Factura-Electronica.pdf">Manual de factura</a><a href="/2026/Programa-Navidad.pdf">Programa Navidad</a><a href="/2026/documento.pdf">Documento</a></main>')
        self.assertEqual(recovery.document_links(doc,URL),['https://www.galdar.es/2026/Programa-Navidad.pdf'])
    def test_model_failure_preserves_existing_catalogue(self):
        old=dict(title='Festival anterior',start='2026-12-08T19:00:00',end=None,municipality='Gáldar',venue='Centro Cultural Guaires',category='musica',free=1,price='Gratis',details='',source_name=SOURCE,source_url=DETAIL,status='approved')
        sync.upsert(self.conn,old)
        before=[tuple(r) for r in self.conn.execute('SELECT * FROM events')]
        with patch.object(recovery,'call_model',side_effect=RuntimeError('API unavailable')):
            a=self.run_recovery(self.failure())
        self.assertEqual(a['api_calls'],1);self.assertEqual(a['added'],0);self.assertEqual(a['sources'][0]['status'],'ai_or_validation_error')
        self.assertEqual([tuple(r) for r in self.conn.execute('SELECT * FROM events')],before)

    def test_lpa_exact_pdf_www_alias_preferred_and_external_rejected(self):
        source="LPA Cultura · agenda municipal oficial"
        url="https://lpacultura.com/programs"
        target="https://www.lpacultura.com/storage/notices/Navidad/2026/programa.pdf"
        called=[]
        self.assertTrue(recovery.same_host(target,url))
        self.assertFalse(recovery.same_host("https://evil.example/programa.pdf",url))
        result=self.run_recovery([dict(source=source,found=0,error="PDF cambió",
            detail_errors=[dict(url="https://lpacultura.com/events/navidad"),
                           dict(url=target),dict(url="https://evil.example/evil.pdf")])],
            source_map={source:(url,"Las Palmas de Gran Canaria")},
            fetch_pdf=lambda u:called.append(u) or b"invalid",
            fetch_html=lambda u:self.fail("generic page fetched"))
        self.assertEqual(called,[target])
        self.assertEqual(result["sources"][0]["url"],target)

if __name__=='__main__':unittest.main()
