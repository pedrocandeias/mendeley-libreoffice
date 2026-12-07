import unittest
import context
from mlo import mendeley_api,styles

class TestStandardMetadata(unittest.TestCase):
    def test_standard_number_and_second_edition_from_api(self):
        rec=mendeley_api.map_document({'id':'standard','type':'report','title':'Basic human body measurements for technological design — Part 1: Body measurement definitions and landmarks','authors':[{'last_name':'International Organization for Standardization'}],'year':2017,'revision':'ISO 7250-1:2017','edition':'2','publisher':'ISO','websites':['https://www.iso.org/standard/65246.html']})
        entry=styles.get_style('apa-pt').entry(rec)
        self.assertEqual(str(entry),'International Organization for Standardization. (2017). Basic human body measurements for technological design — Part 1: Body measurement definitions and landmarks (ISO 7250-1:2017; 2.ª ed.). ISO. https://www.iso.org/standard/65246.html')
        self.assertIn('2nd ed.',styles.get_style('apa').entry(rec))
        self.assertEqual(styles.get_style('apa-pt').citation([{'rec':rec}]),'(International Organization for Standardization, 2017)')
        self.assertEqual([entry[a:b] for a,b in entry.spans],[rec['title']])
    def test_no_duplicate_standard_number_and_no_invented_edition(self):
        rec={'type':'report','authors':[{'family':'ASTM International','given':''}],'year':2024,'title':'Standard guide (ASTM F3661-24)','number':'ASTM F3661-24','doi':'10.1520/F3661-24'}
        entry=styles.get_style('apa-pt').entry(rec)
        self.assertEqual(entry.count('ASTM F3661-24'),1)
        self.assertNotIn('ed.',entry)
        self.assertTrue(entry.endswith('https://doi.org/10.1520/F3661-24'))
    def test_reports_without_number_remain_unchanged(self):
        rec={'type':'report','authors':[{'family':'Gordon','given':'Claire C.'}],'year':1989,'title':'1988 anthropometric survey','publisher':'Army'}
        self.assertEqual(str(styles.get_style('apa-pt').entry(rec)), 'Gordon, C. C. (1989). 1988 anthropometric survey. Army.')

if __name__=='__main__':unittest.main()
