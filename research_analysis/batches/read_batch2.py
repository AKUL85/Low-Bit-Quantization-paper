import sys,re,json
from pathlib import Path
ps=json.load(open('research_analysis/batches/batch2.json'))
for k in sys.argv[1:]:
 p=next(p for p in ps if p['paper_key']==k); print('\n===== ',k,p['title'],' ====')
 if not p['text_path']:print('UNAVAILABLE');continue
 pages=Path(p['text_path']).read_text().split('\f')
 for i,t in enumerate(pages):
  # Relevant body pages selected by actual section headers; includes entire page.
  headings=[l.strip() for l in t.splitlines() if re.match(r'^\s*(?:\d+(?:\.\d+)*\.?\s+|[IVX]+\.\s+)(?:Experiment|Evaluation|Empirical|Result|Conclusion|Discussion|Limitations|Future|Data|Benchmark|Method|Approach|Practical)',l,re.I)]
  if headings:
   print(f'\n[PDF page {i+1}; headings: {headings}]\n'+'\n'.join(' '.join(l.split()) for l in t.splitlines()))
