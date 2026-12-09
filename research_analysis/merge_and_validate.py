import csv,json,re,hashlib,collections
from pathlib import Path
B=Path(__file__).resolve().parent;T=B/'tables';R=B.parent
rows=[]
for i in range(1,4):
 with open(T/f'papers_batch{i}.csv') as f:rows+=list(csv.DictReader(f))
rows.sort(key=lambda x:x['paper_key']);manifest=json.load(open(B/'corpus_manifest.json'));M={x['paper_key']:x for x in manifest}
assert len(rows)==160 and len(set(x['paper_key'] for x in rows))==160
assert set(x['paper_key'] for x in rows)==set(M)
cols=list(rows[0]);assert all(set(x)==set(cols) for x in rows)
# Make explicit publication-year correction without altering original metadata.
for x in rows:
 if x['paper_key']=='P032':
  x['year']='2022';x['verification_notes']+=' Root verified PoPETs 2022(1):460–480; original metadata year2021 corrected in derived output.'
with open(T/'paper_comparison.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
patterns={
 'CIFAR-10':r'cifar[\s-]*10(?!0)|cifar[\s-]*10/100',
 'CIFAR-100':r'cifar[\s-]*100|cifar[\s-]*10/100',
 'CINIC-10':r'cinic[\s-]*10',
 'TinyImageNet':r'tiny[\s-]*imagenet',
 'Mini-ImageNet':r'mini[\s-]*imagenet',
 'ImageNet (family; inspect variant)':r'(?<!tiny)(?<!mini)(?<!tiny-)(?<!mini-)(?<!tiny )(?<!mini )\bimagenet',
 'MNIST':r'(?<!fashion-)(?<!fashion )\bmnist\b',
 'Fashion-MNIST':r'fashion[\s-]*mnist',
 'Adult':r'\badult\b',
 'UTKFace':r'utk[\s-]*face',
 'FER2013':r'fer[\s-]*2013',
 'CelebA':r'celeba',
 'Purchase (family; inspect variant)':r'purchase',
 'Texas (family; inspect variant)':r'texas',
 'Location':r'\blocation\b',
 'SST (family; inspect variant)':r'\bsst[\s-]?[25]?\b',
 'WikiMIA':r'wikimia',
 'MIMIR':r'mimir',
 'WikiText (family)':r'wikitext',
 'C4':r'\bc4\b',
 'SMolInstruct':r'smolinstruct',
 'TDC/ADMET':r'\badmet\b|tdcadmet|\btdc\b',
 'Dolly-15k':r'dolly',
 'AG News':r'ag[\s-]*news',
 'IMDB':r'\bimdb\b'}
use=[];overlap=[]
for name,pattern in patterns.items():
 selected=[x for x in rows if M[x['paper_key']]['text_path'] and re.search(pattern,x['datasets'],re.I)]
 for x in selected:use.append(dict(dataset_family=name,paper_key=x['paper_key'],title=x['title'],extracted_datasets=x['datasets'],evidence_locators=x['evidence_locators'],note='Family matched in extracted dataset field; inspect exact role (training/evaluation/calibration) and variant before comparison.'))
 if selected:overlap.append(dict(dataset_family=name,paper_count=len(selected),paper_keys=';'.join(x['paper_key'] for x in selected),note='Derived from human-readable extraction fields, not automated fulltext mentions. Family-level counts may include reviewed literature, distinct variants or calibration roles; not counts of independent original experiments or evidence of identical protocols.'))
for fname,data in [('dataset_usage_evidence.csv',use),('dataset_overlap.csv',sorted(overlap,key=lambda x:-x['paper_count']))]:
 with open(T/fname,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
required=['read_scope','problem','methodology','models','datasets','benchmarks','results','limitations_author','limitations_inferred','future_work','evidence_locators','verification_notes']
empty=[(x['paper_key'],c) for x in rows for c in required if not x[c].strip()]
assert not empty,empty
assert all('abstract only' not in x['read_scope'].lower() for x in rows if M[x['paper_key']]['text_path'])
hashes=[]
for x in manifest:
 if x['local_path']:
  actual=hashlib.sha256((R/x['local_path']).read_bytes()).hexdigest()
  assert actual==x['sha256_actual']==x['sha256'],x['paper_key'];hashes.append(x['paper_key'])
report=(R/'RESEARCH_GAP_AND_PROPOSAL.md').read_text()
assert '{{' not in report
refs=set(re.findall(r'\*\*(P\d{3})\.',report));cited=set(re.findall(r'(?<![A-Za-z0-9])P\d{3}(?![0-9])',report));assert cited<=refs,(cited-refs)
assert all((R/x['local_path']).exists() for x in manifest if x['local_path'])
summary={'indexed_records':160,'unique_paper_rows':len(rows),'local_fulltexts':len(hashes),'local_pdf_pages':sum(x['pages'] for x in manifest),'pdf_hashes_unchanged':len(hashes),'unavailable_keys':[x['paper_key'] for x in manifest if not x['text_path']],'missing_required_cells':empty,'report_words':len(report.split()),'report_reference_entries':len(refs),'dataset_family_rows':len(overlap),'read_scope_boundary':'Selected substantive fulltext sections and relevant appendices; not exhaustive line-by-line reading/proof verification.','validation':'Structural and provenance checks only; not independent scientific replication.'}
(B/'validation_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2));print('top dataset families',[(x['dataset_family'],x['paper_count']) for x in sorted(overlap,key=lambda x:-x['paper_count'])[:10]])
