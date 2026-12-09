import re,json,sys
from pathlib import Path
P={x['paper_key']:x for x in json.load(open('research_analysis/batches/batch2.json'))}
for k in sys.argv[1:]:
 p=P[k];print('\n###',k)
 if not p['text_path']:continue
 pages=Path(p['text_path']).read_text().split('\f')
 refs=next((i for i,p in enumerate(pages) if re.search(r'(?mi)^\s*(?:\d+\.?\s+)?REFERENCES\s*$',p)),len(pages))
 choices=[]
 for i,t in enumerate(pages[:refs+1]):
  if i<2:continue
  score=len(re.findall(r'(?i)(dataset|we use|we evaluate|we train|experiment|Table|baseline|benchmark)',t))
  choices.append((score,i,t))
 choices.sort(reverse=True)
 for _,i,t in choices[:1]:
  print('[FULL EXPERIMENT PAGE',i+1,']');print('\n'.join(' '.join(l.split()) for l in t.splitlines()))
