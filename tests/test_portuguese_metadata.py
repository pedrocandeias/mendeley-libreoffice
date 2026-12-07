import copy
import json
import os
import tempfile
import unittest
from unittest.mock import patch

import context
from mlo import config, engine, mendeley_api, styles

DINED = {
    'id': 'dined-test', 'type': 'webpage',
    'title': 'DINED: 1D anthropometric database',
    'authors': [{'family': 'Delft University of Technology', 'given': ''}],
    'year': None, 'url': 'https://dined.io.tudelft.nl/en/database/tool',
    'resource_type': 'database', 'accessed': '2026-05-02',
}


class TestPortugueseMetadata(unittest.TestCase):
    def test_no_date_and_database_reference(self):
        cites, entries = engine.process([{'items': [{'rec': DINED}]}], styles.get_style('apa-pt'))
        self.assertEqual(cites, ['(Delft University of Technology, s.d.)'])
        self.assertEqual(entries[0], 'Delft University of Technology. (s.d.). DINED: 1D anthropometric database [Base de dados]. Consultado em 2 de maio de 2026, em https://dined.io.tudelft.nl/en/database/tool')
        self.assertEqual([entries[0][a:b] for a,b in entries[0].spans], [DINED['title']])
        self.assertIsNone(DINED['year'])

    def test_english_and_dated_records_remain_unchanged(self):
        rec = dict(DINED, year=2024)
        a=styles.get_style('apa');p=styles.get_style('apa-pt')
        self.assertEqual(a.citation([{'rec':rec}]), p.citation([{'rec':rec}]))
        self.assertIn('(n.d.)', a.entry(DINED))
        self.assertIn('[Database]', a.entry(DINED))
        self.assertIn('Retrieved May 2, 2026, from', a.entry(DINED))
        for key in ['resource_type','accessed']:rec.pop(key)
        self.assertEqual(a.entry(rec),p.entry(rec))

    def test_missing_invalid_dates_not_invented(self):
        for value in [None, '', '2026-02-30', '2026-05', 2026]:
            rec=dict(DINED, accessed=value)
            self.assertNotIn('Consultado', styles.get_style('apa-pt').entry(rec))

    def test_sync_retains_metadata_without_mutating_remote_records(self):
        remote = mendeley_api.map_document({'id':'dined-test','type':'web_page','title':DINED['title'],'authors':[{'last_name':'Delft University of Technology'}],'websites':[DINED['url']]})
        other = dict(remote,id='other-test')
        originals=copy.deepcopy([remote,other])
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'XDG_CONFIG_HOME':temp}):
            config._save_json('record_overrides.json', {'dined-test': {'resource_type':'database','accessed':'2026-05-02','year':2026,'title':'must not override'}})
            with patch.object(mendeley_api, 'MendeleyClient') as client:
                client.return_value.fetch_library.return_value=[remote,other]
                for _ in range(2):
                    records=config.sync_api_library({})
                    self.assertEqual(records,config.load_library({'source':'api'}))
                    self.assertEqual(records[0]['accessed'],'2026-05-02')
                    self.assertEqual(records[0]['resource_type'],'database')
                    self.assertIsNone(records[0]['year'])
                    self.assertEqual(records[0]['title'],DINED['title'])
                    self.assertEqual(records[1],other)
                    cites,entries=engine.process([{'items':[{'rec':records[0]}]}],styles.get_style('apa-pt'))
                    self.assertIn('s.d.',cites[0]);self.assertIn('2 de maio de 2026',entries[0])
            self.assertEqual([remote,other],originals)

if __name__=='__main__':unittest.main()
