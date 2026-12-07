"""Comparative commitment microbenchmarks; Python stdlib, one thread.
Models, not production implementations. All roots use SHA-384.
"""
import hashlib,struct,random,time,statistics,json,platform,sys,gc
from collections import defaultdict
from dataclasses import dataclass
SEED=20261207; READ,INC,WRITE=range(3);SC={READ,INC};DEPTH=256
class Hash:
 def __init__(self):self.calls=0;self.bytes=0
 def __call__(self,t,*xs):
  b=struct.pack('>I',len(t))+t+b''.join(struct.pack('>I',len(x))+x for x in xs);self.calls+=1;self.bytes+=len(b);return hashlib.sha384(b).digest()
def I(x):return struct.pack('>q',x)
def M(x):return bytes([x+1])
@dataclass(frozen=True)
class Event:
 id:int;ops:tuple
 def body(self):return I(self.id)+b''.join(I(k)+M(m)+I(v) for k,m,v in self.ops)
class SMT:
 def __init__(self,H):
  self.H=H;self.nodes={};self.keys={};self.empty=[b'']*(DEPTH+1);self.empty[-1]=H(b'empty')
  for d in range(DEPTH-1,-1,-1):self.empty[d]=H(b'node',self.empty[d+1],self.empty[d+1])
 def update(self,items):
  H=self.H;nodes=self.nodes;empty=self.empty;dirty=set()
  for k,v in items.items():
   p=int.from_bytes(H(b'key',I(k))[:32],'big');assert self.keys.setdefault(p,k)==k
   nodes[DEPTH,p]=H(b'leaf',I(k),v);dirty.add(p)
  for d in range(DEPTH-1,-1,-1):
   if not dirty:break
   dirty={p>>1 for p in dirty}
   for p in dirty:nodes[d,p]=H(b'node',nodes.get((d+1,2*p),empty[d+1]),nodes.get((d+1,2*p+1),empty[d+1]))
  return nodes.get((0,0),empty[0])
class Engine:
 def __init__(self,kind):
  self.kind=kind;self.H=Hash();self.values={};self.ids=set();self.receipts={};self.cells={};self.dirty=set();self.head=self.H(b'genesis');self.peaks=[];self.edges=0;self.events={};self.pending={};self.smt=SMT(self.H) if kind in ('ssc','dag') else None
 def add(self,e):
  H=self.H;assert e.id not in self.ids;self.ids.add(e.id);out=[];effects=[]
  for k,m,v in e.ops:
   if m==READ:out.append(I(k)+I(self.values.get(k,0)))
   else:self.values[k]=(self.values.get(k,0)+v) if m==INC else v;effects.append(I(k)+M(m)+I(v))
  self.receipts[e.id]=tuple(out);b=H(b'body',e.body(),b''.join(out),b''.join(effects))
  if self.kind=='chain':self.head=H(b'chain',self.head,b);return
  if self.kind=='mmr':
   p=b;d=0
   while d<len(self.peaks) and self.peaks[d] is not None:p=H(b'log-node',self.peaks[d],p);self.peaks[d]=None;d+=1
   if d==len(self.peaks):self.peaks.append(p)
   else:self.peaks[d]=p
   return
  if self.kind=='ssc':
   fp=[(k,m) for k,m,v in e.ops]+[(-e.id-1,WRITE)];pred=[];updates=[]
   for k,m in fp:
    c,old,s=self.cells[k] if k in self.cells else (H(b'key-genesis',I(k)),-1,set())
    join=bool(s) and old==m and m in SC
    if s and not join:c=H(b'close',I(k),c,M(old),self.setroot(s))
    pred.append(I(k)+c);updates.append((k,c,m,s if join else set()))
   h=H(b'event',b,*pred)
   for k,c,m,s in updates:s.add(h);self.cells[k]=(c,m,s);self.dirty.add(k)
  else:
   # Merkle causal DAG: explicit edges to preceding conflicting group.
   pred=set();updates=[]
   for k,m,v in e.ops:
    old,closed,opened=self.cells.get(k,(-1,set(),set()))
    if not (opened and old==m and m in SC):closed,opened=opened,set()
    pred.update(closed);updates.append((k,m,closed,opened))
   self.edges+=len(pred);h=H(b'dag-event',b,*sorted(pred));self.events[e.id]=h;self.pending[e.id]=h
   for k,m,c,s in updates:s.add(h);self.cells[k]=(m,c,s)
 def setroot(self,s):return self.H(b'set',*sorted(s))
 def root(self):
  if self.kind=='chain':return self.head
  if self.kind=='mmr':return self.H(b'log-root',I(len(self.ids)),*(p for p in reversed(self.peaks) if p is not None))
  if self.kind=='ssc':
   items={k:self.H(b'cell',I(k),c,M(m),self.setroot(s)) for k in self.dirty for c,m,s in [self.cells[k]]};self.dirty.clear()
  else:items=self.pending;self.pending={}
  return self.smt.update(items)
KINDS=('chain','mmr','ssc','dag')
def run(kind,es,batch):
 z=Engine(kind);h0=z.H.calls;b0=z.H.bytes;t=time.perf_counter_ns()
 for j,e in enumerate(es,1):
  z.add(e)
  if j%batch==0:z.root()
 if len(es)%batch:z.root()
 s=(time.perf_counter_ns()-t)/1e9
 return {'seconds':s,'events_s':len(es)/s,'hashes_event':(z.H.calls-h0)/len(es),'hash_input_bytes_event':(z.H.bytes-b0)/len(es),'smt_nodes':len(z.smt.nodes) if z.smt else 0,'dag_edges':z.edges},z

def workload(n,keys,foot,mix):
 r=random.Random(SEED);return [Event(j,tuple((k,r.choices((READ,INC,WRITE),mix)[0],r.randrange(-5,6)) for k in sorted(r.sample(range(keys),foot)))) for j in range(n)]
def invariant():
 a=Event(0,((0,INC,1),));b=Event(1,((0,INC,2),));c=Event(2,((0,WRITE,9),));d=Event(3,((1,READ,0),));out={}
 for k in KINDS:
  roots=[run(k,es,2)[1].root() for es in ([a,b,c,d],[b,d,a,c],[a,c,b,d])];out[k]={'independent_swap_same':roots[0]==roots[1],'dependent_swap_diff':roots[0]!=roots[2]};assert roots[0]!=roots[2] and (roots[0]==roots[1])==(k in ('ssc','dag'))
 return out

def summary(es):
 a=defaultdict(set)
 for e in es:
  for k,m,v in e.ops:a[k].add(m)
 return a

def compatible(a,b):return all(len(a[k]|b[k])==1 and next(iter(a[k])) in SC for k in a.keys()&b.keys())
def merge_tests(n,shape):
 import copy
 p=[Event(j,((j%64,INC,1),)) for j in range(n)]
 q=[Event(n+j,(((64 if shape=='disjoint' else 0)+j%64,WRITE if shape=='conflict' and j==0 else INC,2),)) for j in range(n)]
 a,b=summary(p),summary(q);rows=[]
 for k in KINDS:
  _,l=run(k,p,n);_,r=run(k,q,n);_,target=run(k,p+q,2*n);expect=target.root();times=[];hs=[]
  for _ in range(3):
   z=copy.deepcopy(l) if k in ('chain','mmr') else Engine(k)
   if z.smt:
    z.smt.nodes=l.smt.nodes.copy();z.smt.keys=l.smt.keys.copy()
    if hasattr(z.smt,"top"):z.smt.top=l.smt.top
   h0=z.H.calls;t=time.perf_counter_ns();ok=compatible(a,b) and not l.ids&r.ids
   if ok:
    if k in ('chain','mmr'):
     for e in q:z.add(e)
    else:
     z.ids=l.ids|r.ids;z.receipts=l.receipts|r.receipts;z.values=l.values.copy()
     for key,v in r.values.items():z.values[key]=z.values.get(key,0)+v
     if k=='ssc':
      z.cells=l.cells.copy()
      for key,cell in r.cells.items():
       if key in z.cells:
        c,m,s=z.cells[key];assert (c,m)==cell[:2];z.cells[key]=(c,m,s|cell[2])
       else:z.cells[key]=cell
      z.dirty=set(r.cells)
     else:
      z.events=l.events|r.events;z.pending=r.events.copy();z.cells=l.cells.copy()
      for key,cell in r.cells.items():
       if key in z.cells:
        m,c,s=z.cells[key];assert m==cell[0] and c==cell[1];z.cells[key]=(m,c,s|cell[2])
       else:z.cells[key]=cell
    root=z.root()
   times.append((time.perf_counter_ns()-t)/1e6);hs.append(z.H.calls-h0)
   if ok:
    assert root==expect and z.values==target.values and z.receipts==target.receipts
    follow=Event(2*n,((0,WRITE,7),));_,extended=run(k,p+q+[follow],2*n+1);z.add(follow);assert z.root()==extended.root() and z.values==extended.values and z.receipts==extended.receipts
  rows.append({'kind':k,'n_per_branch':n,'shape':shape,'accepted':ok,'median_ms':statistics.median(times),'hashes':statistics.median(hs),'samples_ms':times})
 return rows

def main():
 rows=[]
 for name,keys,foot,mix,n,batch in [('wide mixed',4096,2,(3,4,3),600,60),('contended mixed',32,2,(3,4,3),600,60),('hot commuting',1,1,(0,1,0),600,60),('hot phase change',1,1,(0,1,0),600,60),('wide per-event',4096,2,(3,4,3),160,1),('hot per-event',1,1,(0,1,0),160,1)]:
  es=workload(n,keys,foot,mix)
  if name=='hot phase change':es[-1]=Event(n-1,((0,WRITE,1),))
  trial={k:[] for k in KINDS};ref=None
  for rep in range(3):
   for k in KINDS[rep:]+KINDS[:rep]:
    gc.collect();m,z=run(k,es,batch);trial[k].append(m)
    if ref is None:ref=(z.values,z.receipts)
    assert (z.values,z.receipts)==ref
    del z
  for k,vs in trial.items():
   row={'workload':name,'n':n,'keys':keys,'footprint':foot,'batch':batch,'kind':k};row.update({x:statistics.median(v[x] for v in vs) for x in vs[0]});row['samples_s']=[v['seconds'] for v in vs];rows.append(row)
  print(name,[(k,round(statistics.median(x['events_s'] for x in v))) for k,v in trial.items()],file=sys.stderr,flush=True)
 merges=[]
 for n in (64,256):
  for shape in ('disjoint','shared INC','conflict'):merges+=merge_tests(n,shape)
 cpu=next((l.split(':',1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')),'unknown')
 print(json.dumps({'seed':SEED,'python':platform.python_version(),'cpu':cpu,'depth':DEPTH,'hash':'SHA-384','repeats':3,'invariance':invariant(),'updates':rows,'merges':merges,'merge_continuation_verified':True},indent=2))
if __name__=='__main__':main()
