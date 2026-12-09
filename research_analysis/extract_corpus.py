import csv,json,hashlib,subprocess,concurrent.futures
from pathlib import Path
root=Path(__file__).resolve().parent.parent
out=root/'research_analysis'; papers=json.load(open(root/'metadata/papers.json'))
def extract(pair):
 i,p=pair; q=dict(p); q['paper_key']=f'P{i+1:03}'; f=root/p['local_path'] if p.get('local_path') else None
 q['text_path']=''; q['read_status']='unavailable'; q['pages']=0
 if f and f.exists():
  target=out/'fulltext'/f'{q["paper_key"]}.txt'
  r=subprocess.run(['pdftotext','-layout',str(f),str(target)],capture_output=True,text=True)
  q['extraction_error']=r.stderr; q['sha256_actual']=hashlib.sha256(f.read_bytes()).hexdigest()
  if r.returncode==0:
   t=target.read_text(errors='replace'); q.update(text_path=str(target.relative_to(root)),read_status='full_text_extracted',pages=t.count('\f'),characters=len(t))
 return q
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: data=list(pool.map(extract,enumerate(papers)))
(out/'corpus_manifest.json').write_text(json.dumps(data,indent=2))
for k in range(3):
 batch=data[k::3]; (out/'batches'/f'batch{k+1}.json').write_text(json.dumps(batch,indent=2))
subprocess.run(['pdftotext','-layout',str(root/'Quantization Membership Inference Privacy Audit.pdf'),str(out/'fulltext/source_audit.txt')])
print('records',len(data),'extracted',sum(x['read_status']=='full_text_extracted' for x in data),'pages',sum(x['pages'] for x in data))
print('unavailable',[(x['paper_key'],x['title']) for x in data if not x['text_path']])
