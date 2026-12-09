import json,csv,collections,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent; root=base.parent
p=json.load(open(base/'corpus_manifest.json')); g=json.load(open(root/'graphify-out/graph.json')); nodes={n['id']:n for n in g['nodes']}; byid={x['id']:x for x in p}; keys={k:x['paper_key'] for k,x in byid.items()}
def csvout(name,rows):
 if rows:
  with open(base/'tables'/name,'w') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
C=collections.Counter(e['relation'] for e in g['links']);adj={k:set() for k in byid}; incoming=collections.Counter();cross=collections.Counter();comm=collections.defaultdict(list)
for k,n in nodes.items():
 if k in byid:comm[n['community']].append(k)
for e in g['links']:
 a,b=e['source'],e['target']
 if e['relation']=='cites' and a in byid and b in byid:
  adj[a].add(b);adj[b].add(a);incoming[b]+=1
  if nodes[a]['community']!=nodes[b]['community']:cross[(nodes[a]['community'],nodes[b]['community'])]+=1
bet=dict.fromkeys(adj,0.0)
for s in adj:
 S=[];P={v:[] for v in adj};sig=dict.fromkeys(adj,0);sig[s]=1;d=dict.fromkeys(adj,-1);d[s]=0;Q=collections.deque([s])
 while Q:
  v=Q.popleft();S.append(v)
  for w in adj[v]:
   if d[w]<0:Q.append(w);d[w]=d[v]+1
   if d[w]==d[v]+1:sig[w]+=sig[v];P[w].append(v)
 delta=dict.fromkeys(adj,0.0)
 while S:
  w=S.pop()
  for v in P[w]:delta[v]+=sig[v]/sig[w]*(1+delta[w])
  if w!=s:bet[w]+=delta[w]
for v in bet:bet[v]/=((len(adj)-1)*(len(adj)-2))
rows=[]
for c,ids in sorted(comm.items()):
 ranked=sorted(ids,key=lambda k:incoming[k],reverse=True)
 rows.append(dict(community=c,name=nodes[ids[0]]['community_name'],papers=len(ids),accessible=sum(bool(byid[k]['text_path']) for k in ids),top_cited='; '.join(f'{keys[k]} {byid[k]["title"]} ({incoming[k]})' for k in ranked[:3]),paper_keys=';'.join(keys[k] for k in ids)))
csvout('graph_clusters.csv',rows)
csvout('graph_bridge_papers.csv',[dict(paper_key=keys[k],title=byid[k]['title'],community=nodes[k]['community_name'],citation_indegree=incoming[k],citation_neighbors=len(adj[k]),neighbor_communities=len(set(nodes[v]['community'] for v in adj[k])),citation_projection_betweenness=round(bet[k],6)) for k in sorted(adj,key=lambda k:bet[k],reverse=True)])
csvout('graph_cross_cluster_citations.csv',[dict(source_cluster=nodes[comm[a][0]]['community_name'],target_cluster=nodes[comm[b][0]]['community_name'],citation_edges=n) for (a,b),n in cross.most_common()])
selected={'P093','P124','P127','P153','P121','P032','P049','P086','P101','P016','P019'}
csvout('graph_core_relationships.csv',[dict(source_key=keys[e['source']],target_key=keys[e['target']],source_title=byid[e['source']]['title'],target_title=byid[e['target']]['title'],relation=e['relation'],evidence=' | '.join(e.get('evidence',[])),weight=e.get('weight'),interpretation='Citation/keyword relation only; does not establish agreement or empirical result') for e in g['links'] if e['source'] in keys and e['target'] in keys and keys[e['source']] in selected and keys[e['target']] in selected])
seen=set();components=[]
for k in adj:
 if k in seen:continue
 q=[k];seen.add(k);cs=[]
 while q:
  v=q.pop();cs.append(v)
  for w in adj[v]-seen:seen.add(w);q.append(w)
 components.append(cs)
s={'nodes':len(nodes),'papers':len(p),'source_documents':len(nodes)-len(p),'edge_counts':dict(C),'citation_components':sorted(map(len,components),reverse=True),'graph_sha256':hashlib.sha256((root/'graphify-out/graph.json').read_bytes()).hexdigest(),'method':'Preserve supplied Louvain community assignments; compute normalized betweenness on unweighted undirected citation-only simple projection. Keyword edges excluded from centrality. No re-clustering.'}
(base/'graph_statistics.json').write_text(json.dumps(s,indent=2)); print(json.dumps(s,indent=2));print('Top bridges',[(keys[k],byid[k]['title'],round(bet[k],3)) for k in sorted(bet,key=bet.get,reverse=True)[:10]])
