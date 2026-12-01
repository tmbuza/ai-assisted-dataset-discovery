"""Reproduce discovery selection and metadata plots; no sequencing downloads or microbial tests."""
from pathlib import Path
import hashlib,json,platform,sys
from datetime import datetime,timezone
import pandas as pd,numpy as np,openpyxl,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'data/source';OUT=ROOT/'data/derived';FIG=ROOT/'assets/figures'
CORE={'Age':'age_years','Sex':'sex_recorded','BMI':'bmi','Province':'province','Smoking':'smoking','Drug':'drug_recorded'}
MISSING={'','na','n/a','nan','null','unknown','not collected','not provided','not applicable'}
SEXES=['Female','Male'];GROUPS=['18–39','40–59','60–99'];COLORS={'Female':'#087f8c','Male':'#7756a5'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(d,name):d.to_csv(OUT/name,sep='\t',index=False,lineterminator='\n')
def metadata(w,n):
 d=pd.read_excel(w,sheet_name=f'Table S{n}',header=2,keep_default_na=False);d=d.rename(columns={d.columns[0]:'sample_id',**CORE})
 keys=['sample_id',*CORE.values()]
 if not set(keys)<=set(d):raise ValueError(f'S{n}: source headers changed')
 d=d[keys].copy()
 for c in d:
  if d[c].dtype=='object':d[c]=d[c].map(lambda x:pd.NA if pd.isna(x) or str(x).strip().lower() in MISSING else str(x).strip())
 if d.sample_id.isna().any() or d.sample_id.duplicated().any():raise ValueError(f'S{n}: duplicate/missing sample ID')
 age=pd.to_numeric(d.age_years,errors='coerce')
 if (d.age_years.notna()&age.isna()).any() or (age.dropna()<0).any() or (age.dropna()>120).any():raise ValueError(f'S{n}: unrecognized/implausible age')
 d.age_years=age
 if set(d.sex_recorded.dropna())-set(SEXES):raise ValueError(f'S{n}: unexpected sex labels; review instead of recoding')
 return d

def plots(adults,counts,comp):
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white','text.color':'#162b3a'})
 def finish(fig,name):
  fig.savefig(FIG/(name+'.png'),dpi=180,bbox_inches='tight');plt.close(fig)
 fig,axes=plt.subplots(1,2,figsize=(11.6,4.5),sharex=True,sharey=True)
 for ax,sex in zip(axes,SEXES):
  v=adults.loc[adults.sex_recorded==sex,'age_years'];ax.hist(v,bins=np.arange(15,105,5),color=COLORS[sex],edgecolor='white')
  ax.set_title(f'{sex} (n = {len(v)})',loc='left',fontsize=13);ax.set_xlabel('Recorded age (years)');ax.set_xlim(15,100);ax.set_xticks([18,30,40,50,60,70,80,90,99]);ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True)
 axes[0].set_ylabel('Sample records per 5-year bin');fig.suptitle('Adult age coverage by recorded sex',x=.07,ha='left',fontsize=16,fontweight='bold')
 fig.text(.07,.015,'Source: Wu et al. (2024), Table S3; age ≥18. Coverage only; no age/sex effects on microbes are tested.',fontsize=9,color='#526373');fig.tight_layout(rect=(0,.055,1,.92));finish(fig,'age-distribution-by-sex')
 fig,ax=plt.subplots(figsize=(9.4,4.8));x=np.arange(3);width=.34
 for offset,sex in [(-width/2,'Female'),(width/2,'Male')]:
  vals=[int(counts.loc[(counts.age_group==g)&(counts.sex_recorded==sex),'n'].iloc[0]) for g in GROUPS]
  bars=ax.bar(x+offset,vals,width,label=sex,color=COLORS[sex]);ax.bar_label(bars,padding=4,fontsize=12)
 ax.set_xticks(x,GROUPS);ax.set_xlabel('Descriptive age bands (years)');ax.set_ylabel('Eligible sample records');ax.set_ylim(0,max(counts.n)*1.23);ax.set_title('Sample counts across age and recorded sex',loc='left',fontsize=15,pad=18);ax.legend(frameon=False,ncol=2);ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True)
 fig.text(.08,.015,'Source: Table S3; n = 280. Unequal cells identify design limits; these bands are not a prescribed analysis model.',fontsize=9,color='#526373');fig.tight_layout(rect=(0,.06,1,1));finish(fig,'age-group-counts-by-sex')
 variables=list(CORE.values());fig,ax=plt.subplots(figsize=(11.6,6));ys=np.arange(6);h=.23
 for i,(cohort,color) in enumerate(zip(['All recruited (S1)','Health-screened (S2)','Selected adults'],['#b7c6cf','#577d94','#087f8c'])):
  d=comp.loc[comp.cohort==cohort].set_index('field').loc[variables];bars=ax.barh(ys+(i-1)*h,d.percent_present,h,label=f'{cohort} (n={int(d.denominator.iloc[0])})',color=color)
  for b,row in zip(bars,d.itertuples()):ax.text(b.get_width()+1,b.get_y()+b.get_height()/2,f'{int(row.present)}/{int(row.denominator)}',va='center',fontsize=8,color='#405363')
 ax.set_yticks(ys,['Age','Recorded sex','BMI','Province','Smoking','Drug field']);ax.invert_yaxis();ax.set_xlim(0,127);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Records with a supplied, nonmissing value (%)');ax.set_title('Metadata completeness before and after selection',loc='left',fontsize=15,pad=20);ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.13),ncol=3,fontsize=9);ax.grid(axis='x',alpha=.16);ax.set_axisbelow(True)
 fig.text(.08,.015,'Source: Tables S1–S3. NA/blank mark missing; the literal answer “None” is retained. Field presence does not independently verify clinical health.',fontsize=9,color='#526373');fig.tight_layout(rect=(0,.08,1,1));finish(fig,'metadata-completeness')

def main():
 OUT.mkdir(parents=True,exist_ok=True);FIG.mkdir(parents=True,exist_ok=True)
 for row in pd.read_csv(SOURCE/'provenance.tsv',sep='\t',keep_default_na=False).itertuples():
  p=SOURCE/row.file
  if not p.is_file() or sha(p)!=row.sha256:raise ValueError('Source hash mismatch: '+row.file)
 w=SOURCE/'Table_1.XLSX';all_records,screened,complete=[metadata(w,n) for n in [1,2,3]]
 for label,d in [('S2',screened),('S3',complete)]:
  if not set(d.sample_id)<=set(all_records.sample_id):raise ValueError(label+' IDs absent from S1')
 if set(screened.loc[screened.age_years.notna()&screened.sex_recorded.notna(),'sample_id'])!=set(complete.sample_id):raise ValueError('S3 is not the complete age/sex subset of S2')
 for left,right in [(all_records,screened),(screened,complete)]:
  j=left.merge(right,on='sample_id',suffixes=('_a','_b'),validate='one_to_one')
  for c in ['age_years','sex_recorded']:
   left_values=j[c+'_a'];right_values=j[c+'_b']
   agrees=(left_values.eq(right_values)|(left_values.isna()&right_values.isna())) if c=='age_years' else (left_values.astype('string').fillna('<missing>')==right_values.astype('string').fillna('<missing>'))
   if not agrees.all():raise ValueError('Conflicting '+c+' across source sheets')
 genus=pd.read_excel(w,sheet_name='Table S9',header=1,usecols=[0]).iloc[:,0].astype(str)
 if genus.duplicated().any() or set(genus)!=set(complete.sample_id):raise ValueError('Genus table IDs differ from metadata')
 archive=pd.read_csv(SOURCE/'PRJNA1114722-runs.tsv',sep='\t',dtype=str,keep_default_na=False)
 required={'sample_alias','sample_accession','run_accession','study_accession','library_strategy','library_layout'}
 if not required<=set(archive) or archive.sample_alias.duplicated().any() or archive.run_accession.duplicated().any():raise ValueError('Archive mapping changed; review before joining')
 if set(archive.sample_alias)!=set(complete.sample_id):raise ValueError('Archive aliases differ from S3 IDs')
 if set(archive.study_accession)!={'PRJNA1114722'} or set(archive.library_strategy)!={'AMPLICON'} or set(archive.library_layout)!={'PAIRED'}:raise ValueError('Unexpected archive study/assay metadata')
 adults=complete.loc[complete.age_years>=18].copy();adults['age_group']=pd.cut(adults.age_years,[18,40,60,100],right=False,labels=GROUPS)
 if adults.age_group.isna().any():raise ValueError('Adult age outside declared plot bands')
 adults=adults.sort_values('sample_id').reset_index(drop=True);adults['health_evidence']='Authors screened subset: Tables S2/S3; see source methods';adults['feature_table']='Table S9 (genus relative abundance)'
 adults=adults.merge(archive,left_on='sample_id',right_on='sample_alias',validate='one_to_one');adults['participant_id_status']='No separate donor key verified; authors describe individuals'
 save(adults,'eligible-adults.tsv');(OUT/'selected-sample-ids.txt').write_text(''.join(x+'\n' for x in adults.sample_id));(OUT/'selected-run-accessions.txt').write_text(''.join(x+'\n' for x in adults.run_accession))
 s2=set(screened.sample_id);s3=set(complete.sample_id);selected=set(adults.sample_id)
 def decision(x):
  if x.sample_id not in s2:return 'exclude','Not in authors health-screened Table S2'
  if x.sample_id not in s3:return 'review','Missing age or sex in health-screened Table S2'
  if x.age_years<18:return 'exclude','Age below 18'
  if x.sample_id in selected:return 'include','Adult in screened complete-metadata subset with verified measurement IDs'
  return 'review','Unexpected source state; review required'
 decisions=all_records[['sample_id','age_years','sex_recorded']].copy();decisions[['decision','reason']]=pd.DataFrame([decision(x) for x in decisions.itertuples()],index=decisions.index);save(decisions,'sample-decisions.tsv')
 counts=adults.groupby(['age_group','sex_recorded'],observed=False).size().rename('n').reset_index();save(counts,'age-sex-counts.tsv')
 comp=[]
 for name,d in [('All recruited (S1)',all_records),('Health-screened (S2)',screened),('Selected adults',adults)]:
  for field in CORE.values():
   n=int(d[field].notna().sum());comp.append({'cohort':name,'field':field,'present':n,'missing':len(d)-n,'denominator':len(d),'percent_present':100*n/len(d)})
 completeness=pd.DataFrame(comp);save(completeness,'metadata-completeness.tsv')
 save(pd.DataFrame([{'stage':name,'n':n} for name,n in [('Recruited (S1)',len(all_records)),('Authors health-screened (S2)',len(screened)),('Complete age and sex (S3)',len(complete)),('Selected adults age >=18',len(adults))]]),'selection-flow.tsv')
 save(pd.DataFrame([{'sample_id':x,'in_genus_table':True,'in_archive':True} for x in adults.sample_id]),'measurement-linkage.tsv')
 summary={'study':'PRJNA1114722','source_sheets':{'S1':len(all_records),'S2':len(screened),'S3':len(complete),'S9_sample_ids':len(genus)},'selected_adult_records':len(adults),'sex_counts':{k:int(v) for k,v in adults.sex_recorded.value_counts().items()},'age_min':float(adults.age_years.min()),'age_max':float(adults.age_years.max()),'age_band_sex_counts':json.loads(counts.to_json(orient='records')),'decision_counts':{k:int(v) for k,v in decisions.decision.value_counts().items()},'verified_raw_mapping_records':len(adults),'verified_genus_mapping_records':len(adults),'separate_participant_id_verified':False,'scope':'Dataset discovery; no sequence download or microbiome association analysis','generated_at_utc':datetime.now(timezone.utc).isoformat()}
 (OUT/'selection-summary.json').write_text(json.dumps(summary,indent=2)+'\n');(OUT/'environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'pandas':pd.__version__,'numpy':np.__version__,'matplotlib':matplotlib.__version__,'openpyxl':openpyxl.__version__},indent=2)+'\n')
 plots(adults,counts,completeness)
 products=[p for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='generated-checksums.tsv']+list(sorted(FIG.glob('*')))
 save(pd.DataFrame([{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in products]),'generated-checksums.tsv')
 print(json.dumps(summary,indent=2))
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError) as e:sys.exit('ERROR: '+str(e))
