"""Independent verification using openpyxl, csv and counters; no preparation-code imports."""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,math,sys
import openpyxl
ROOT=Path(__file__).resolve().parents[2]
MISSING={'','na','n/a','nan','null','unknown','not collected','not provided','not applicable'}
def missing(x):return x is None or str(x).strip().lower() in MISSING
def rows(path):
 with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f,delimiter='\t'))
def check(ok,message):
 if not ok:raise ValueError(message)
def main():
 source=ROOT/'data/source';out=ROOT/'data/derived'
 for r in rows(source/'provenance.tsv'):check(hashlib.sha256((source/r['file']).read_bytes()).hexdigest()==r['sha256'],'Source changed: '+r['file'])
 w=openpyxl.load_workbook(source/'Table_1.XLSX',read_only=True,data_only=True)
 raw={n:[r for r in w[f'Table S{n}'].iter_rows(min_row=4,values_only=True) if not missing(r[0])] for n in [1,2,3]}
 check([len(raw[n]) for n in [1,2,3]]==[1018,675,613],'Reference source cohort counts differ; review version')
 ids={n:[str(r[0]).strip() for r in raw[n]] for n in raw}
 for n in ids:check(len(ids[n])==len(set(ids[n])),f'Duplicate source ID in S{n}')
 complete={str(r[0]).strip() for r in raw[2] if not missing(r[1]) and not missing(r[2])}
 check(complete==set(ids[3]),'Complete age/sex subset differs from S3')
 adults={str(r[0]).strip():r for r in raw[3] if not missing(r[1]) and float(r[1])>=18}
 check(len(adults)==280,'Reference adult count differs')
 sex=Counter(str(r[2]).strip() for r in adults.values());check(sex=={'Female':123,'Male':157},'Reference adult sex counts differ')
 selected=(out/'selected-sample-ids.txt').read_text().splitlines();check(selected==sorted(adults),'Selected IDs do not exactly reproduce eligible source IDs')
 exported=rows(out/'eligible-adults.tsv');check(len(exported)==len(adults),'Adult metadata row count differs')
 archive={r['sample_alias']:r for r in rows(source/'PRJNA1114722-runs.tsv')}
 genus={str(r[0]).strip() for r in w['Table S9'].iter_rows(min_row=3,max_col=1,values_only=True) if not missing(r[0])};w.close()
 check(genus==set(ids[3]),'Feature table ID set differs')
 for r in exported:
  key=r['sample_id'];original=adults[key]
  check(float(r['age_years'])==float(original[1]) and r['sex_recorded']==str(original[2]).strip(),'Source metadata differs for '+key)
  check(key in genus and key in archive,'Missing measurement mapping for '+key)
  check(all(r[k]==archive[key][k] for k in ['sample_alias','run_accession','sample_accession','study_accession','library_layout','library_strategy']),'Archive mapping differs for '+key)
 check((out/'selected-run-accessions.txt').read_text().splitlines()==[archive[k]['run_accession'] for k in sorted(adults)],'Selected run list differs')
 band=lambda age:'18–39' if age<40 else '40–59' if age<60 else '60–99'
 count=Counter((band(float(r[1])),str(r[2]).strip()) for r in adults.values())
 got={(r['age_group'],r['sex_recorded']):int(r['n']) for r in rows(out/'age-sex-counts.tsv')};check(got==dict(count),'Age/sex coverage cells differ')
 decisions=rows(out/'sample-decisions.tsv');check(len(decisions)==1018 and len({r['sample_id'] for r in decisions})==1018,'Decision table must cover every recruited sample once')
 expected={}
 for r in raw[1]:
  key=str(r[0]).strip()
  if key not in set(ids[2]):expected[key]='exclude'
  elif key not in set(ids[3]):expected[key]='review'
  elif float(r[1])<18:expected[key]='exclude'
  else:expected[key]='include'
 check(all(r['decision']==expected[r['sample_id']] for r in decisions),'Sample decision differs')
 comp=rows(out/'metadata-completeness.tsv');fields={'age_years':1,'sex_recorded':2,'bmi':6,'province':9,'smoking':12,'drug_recorded':26}
 cohorts={'All recruited (S1)':raw[1],'Health-screened (S2)':raw[2],'Selected adults':list(adults.values())}
 check(len(comp)==18,'Completeness output size differs')
 for r in comp:
  cohort=cohorts[r['cohort']];n=sum(not missing(x[fields[r['field']]]) for x in cohort)
  check(int(r['present'])==n and int(r['denominator'])==len(cohort) and int(r['missing'])==len(cohort)-n,'Completeness count differs')
  check(math.isclose(float(r['percent_present']),100*n/len(cohort),rel_tol=1e-10),'Completeness percentage differs')
 summary=json.loads((out/'selection-summary.json').read_text());check(summary['selected_adult_records']==len(adults) and summary['sex_counts']==dict(sex),'Summary count differs');check(summary['decision_counts']==dict(Counter(expected.values())),'Decision summary differs')
 for r in rows(out/'generated-checksums.tsv'):check(hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256'],'Generated file changed: '+r['path'])
 print('PASS: independently reproduced all 280 adult sample IDs, age/sex values, 280 archive mappings, genus-table linkage, six age/sex cells, all 1018 sample decisions, metadata completeness, and file hashes.')
 print('Scientific boundary: source-defined health screening and sample-level linkage do not independently establish clinical health, donor independence, representativeness, or microbiome associations.')
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError) as e:sys.exit('FAIL: '+str(e))
