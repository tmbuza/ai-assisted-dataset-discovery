"""Check meaningful parsing boundaries using small temporary workbooks."""
import sys,tempfile,unittest
from pathlib import Path
import openpyxl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts/python'))
from prepare_metadata import metadata
class MetadataInputs(unittest.TestCase):
 def load(self,rows):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fixture.xlsx';w=openpyxl.Workbook();s=w.active;s.title='Table S1'
   s.append(['Title']);s.append(['Grouped header']);s.append(['Sample','Age','Sex','BMI','Province','Smoking','Drug'])
   for r in rows:s.append(r)
   w.save(p);return metadata(p,1)
 def test_none_is_a_recorded_answer_and_na_is_missing(self):
  d=self.load([['A',18,'Female',22,'NA','No','None'],['B','NA','NA',None,None,'No','None']])
  self.assertEqual(d.drug_recorded.tolist(),['None','None']);self.assertEqual(int(d.age_years.isna().sum()),1);self.assertEqual(int(d.sex_recorded.isna().sum()),1)
 def test_duplicate_id_rejected(self):
  with self.assertRaisesRegex(ValueError,'duplicate'):self.load([['A',18,'Female',22,'Hubei','No','None'],['A',20,'Male',22,'Hubei','No','None']])
 def test_new_sex_category_requires_review(self):
  with self.assertRaisesRegex(ValueError,'unexpected sex'):self.load([['A',18,'Unspecified',22,'Hubei','No','None']])
 def test_implausible_age_rejected(self):
  with self.assertRaisesRegex(ValueError,'implausible'):self.load([['A',-1,'Female',22,'Hubei','No','None']])
 def test_unrecognized_age_rejected(self):
  with self.assertRaisesRegex(ValueError,'unrecognized'):self.load([['A','adult','Female',22,'Hubei','No','None']])
 def test_adult_boundary_preserves_original_ages(self):
  d=self.load([['A',17,'Female',22,'Hubei','No','None'],['B',18,'Male',22,'Hubei','No','None']]);self.assertEqual(d.loc[d.age_years>=18,'sample_id'].tolist(),['B'])
if __name__=='__main__':unittest.main()
