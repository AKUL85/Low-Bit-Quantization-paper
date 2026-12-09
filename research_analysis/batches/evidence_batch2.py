import json,re,sys
from pathlib import Path
P={x['paper_key']:x for x in json.load(open('research_analysis/batches/batch2.json'))}
for k in sys.argv[1:]:
 p=P[k];print('\n###',k,p['title'])
 if not p['text_path']: print('UNAVAILABLE');continue
 pages=Path(p['text_path']).read_text().split('\f'); selected=[]
 # Extract paragraph windows from actual body text, preserving page locators. Abstract-only text is omitted.
 for name,pat in [('METHOD',r'(?i)(?:we (?:propose|develop|introduce)|our (?:method|approach|algorithm))'),('EXPERIMENT',r'(?i)(?:experimental setup|we (?:evaluate|experiment|use)|datasets?\.|benchmark)'),('RESULT',r'(?i)(?:results (?:show|demonstrate)|table [1-9]|we (?:find|observe)|outperform)'),('LIMIT',r'(?i)(?:limitation|future work|threats to validity|conclusion)')]:
  candidates=[]
  for i,pg in enumerate(pages):
   if i==0:continue
   flat=re.sub(r'[ \t]+',' ',pg)
   for m in re.finditer(pat,flat):
    start=max(0,flat.rfind('\n\n',0,m.start()));end=flat.find('\n\n',m.end())
    if end<0:end=len(flat)
    if end-start<200:end=min(len(flat),m.end()+800)
    s=flat[start:end].strip()
    if len(s)>1800:s=flat[max(start,m.start()-150):m.start()+1250]
    if re.search(r'(?i)references\s*\n',flat[:m.start()]):continue
    candidates.append((i+1,s))
  unique=[]
  for z in candidates:
   if z not in unique and z not in selected: unique.append(z)
  take=unique[:2] if name in ['EXPERIMENT','RESULT'] else unique[-1:] if name=='LIMIT' else unique[:1]
  for page,s in take:
   selected.append((page,s));print(f'[{name}, PDF p{page}] {s}')
