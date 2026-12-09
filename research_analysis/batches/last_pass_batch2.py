import csv,re
p='research_analysis/tables/papers_batch2.csv';rows=list(csv.DictReader(open(p)));d={r['paper_key']:r for r in rows}
d['P125']['results']='Table19, NPO on the 8B model with FP4: forget probability35.81 with round-to-nearest versus3.63 with stochastic rounding; retain score50.4 versus91.03 in the reported setting.'
d['P134']['results']='PDF p3: Qwen3-8B ARC accuracy0.4778 with AWQ versus0.5043 with FAQ; Qwen2.5-0.5B WikiText2 perplexity29.1318 versus25.9575.'
d['P137']['results']='Table4: forget accuracy0.430 in full precision versus0.390 after NF4 (change -0.040); retain score0.523, MMLU0.573 and CAD1.143 in the selected setting.'
d['P143']['results']='PDF p9: for 2-bit MNIST, noise sigma increasing from0.1 to0.5 changes AQ-PANN accuracy94.4% to91.5%, versus DoReFa90.5% to58.2%.'
d['P149']['results']='Table1: CIFAR-10 OptiFluence TPR99.6±0.2% at FPR0.1%, versus in-distribution canaries24.6±19.8%; HAM10K100%. DP-SGD on CIFAR-10 at epsilon1 gives TPR1.6%, and epsilon8 gives6.2%. MNIST epsilon<=2 empirical lower bounds are vacuous.'
d['P152']['results']='Table1, MUSE-News: GA-KLR4-bit SURE forget KnowMem34.6/retain32.5 versus proposed method33.0/38.9; NPO-GDR35.9/32.0 versus34.3/37.2. The NoReg setting can still collapse utility to0.'
d['P155']['results']='Table12, W4A4 with channel scaling and LoRA: baseline perplexity13.92/18.44 on WikiText2/C4 versus SliderQuant8.34/11.10.'
fix={'dueutility':'due utility','andclass':'and class','Sal Un':'SalUn','TinyImageNetaverage':'TinyImageNet average','Fine Web Edu':'FineWebEdu','Btokens':'B tokens','downstreamtasks':'downstream tasks','Validationloss':'Validation loss','shotaccuracy':'shot accuracy','notresolved':'not resolved','schedule-freeoptimization':'schedule-free optimization','Sym INT':'SymINT','Beaver Tails':'BeaverTails','GPTQsingle':'GPTQ single','Priv Leak':'PrivLeak','CNN/Daily Mail':'CNN/DailyMail','Bool Q':'BoolQ','Hella Swag':'HellaSwag','Wino Grande':'WinoGrande','andzero-shot':'and zero-shot','WMDPbio':'WMDP bio','TOFUforget':'TOFU forget','Verb Mem':'VerbMem','Know Mem':'KnowMem','Wiki MIA':'WikiMIA','Min K':'Min-K','ReCaLL.':'ReCaLL .','Mo Vie':'Movie','Pub Med':'PubMed','Aug Reg':'AugReg','Noisy SGD':'NoisySGD','Noisy Adam':'NoisyAdam','sign SGD':'signSGD','Movie Lens':'MovieLens','Stack Overflow':'StackOverflow','EMNIST/nextword':'EMNIST/next-word','Gaussian DP':'Gaussian DP'}
for r in rows:
 for f in ['read_scope','problem','methodology','models','datasets','benchmarks','results','limitations_author','limitations_inferred','future_work','evidence_locators','verification_notes']:
  s=r[f]
  for a,b in fix.items():s=s.replace(a,b)
  s=re.sub(r'(?<=[a-z])(?=\d)', ' ',s)
  s=re.sub(r'(?<=\d)(?=[a-z])', ' ',s)
  s=re.sub(r'(?<=\d)(?=[A-Z][a-z])', ' ',s)
  s=re.sub(r'(?<=[A-Z])(?=0\.)',' ',s)
  s=re.sub(r'([,;])(?=\S)',r'\1 ',s)
  s=re.sub(r'(\d) e([+-]?\d)',r'\1e\2',s)
  r[f]=re.sub(' {2,}',' ',s)
with open(p,'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
