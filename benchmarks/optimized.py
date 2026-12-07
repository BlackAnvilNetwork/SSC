"""Alternative authenticated map experiment: canonical compressed binary trie.
NOT the fixed-depth SSC 0.5a map format. Same map in both competing models.
"""
import benchmark as b
import json,random,time,statistics,gc,sys
class Patricia:
 def __init__(self,H):self.H=H;self.nodes={};self.keys={};self.top=None;self.empty=H(b'pat-empty')
 def update(self,items):
  H=self.H
  def branch(bit,l,r):return (l[0],bit,H(b'pat-branch',b.I(bit),l[2],r[2]),l,r)
  def insert(t,p,leaf):
   if t is None:return leaf
   diff=(t[0]^p).bit_length()-1
   if diff>t[1]:return branch(diff,t,leaf) if p>>diff&1 else branch(diff,leaf,t)
   if t[1]<0:return leaf
   bit=t[1];l,r=t[3:]
   if p>>bit&1:return branch(bit,l,insert(r,p,leaf))
   return branch(bit,insert(l,p,leaf),r)
  for k,v in items.items():
   p=int.from_bytes(H(b'key',b.I(k))[:32],'big');assert self.keys.setdefault(p,k)==k
   leaf=(p,-1,H(b'pat-leaf',p.to_bytes(32,'big'),b.I(k),v));self.top=insert(self.top,p,leaf)
  return self.top[2] if self.top else self.empty

def verify():
 r=random.Random(b.SEED);items={k:b.I(k) for k in range(100)};x=Patricia(b.Hash());y=Patricia(b.Hash());a=x.update(items);ks=list(items);r.shuffle(ks)
 for k in ks:z=y.update({k:items[k]})
 assert a==z
 x.update({4:b.I(9)});items[4]=b.I(9);assert x.top[2]==Patricia(b.Hash()).update(items)

def main():
 verify();orig=b.SMT;rows=[]
 for name,keys,foot,mix,n,batch in [('wide mixed',4096,2,(3,4,3),600,60),('contended mixed',32,2,(3,4,3),600,60),('hot commuting',1,1,(0,1,0),600,60),('wide per-event',4096,2,(3,4,3),600,1),('hot per-event',1,1,(0,1,0),600,1),('large phase change',1,1,(0,1,0),1200,60),('large phase change',1,1,(0,1,0),3600,60)]:
  es=b.workload(n,keys,foot,mix)
  if name=='large phase change':es=[b.Event(j,((0,b.INC if j<n//2 else b.READ,1),)) for j in range(n)]
  for tree in ('fixed','compressed'):
   if tree=='fixed' and name!='large phase change':continue
   b.SMT=orig if tree=='fixed' else Patricia
   for kind in ('ssc','dag'):
    vs=[]
    for rep in range(3):
     gc.collect();m,z=b.run(kind,es,batch);vs.append(m);del z
    row={'workload':name,'n':n,'batch':batch,'tree':tree,'kind':kind,**{k:statistics.median(x[k] for x in vs) for k in vs[0]},'samples_s':[x['seconds'] for x in vs]};rows.append(row);print(name,n,tree,kind,round(row['events_s']),round(row['hash_input_bytes_event']),file=sys.stderr,flush=True)
 b.SMT=Patricia;inv=b.invariant();merges=[]
 for n in (64,256):
  for shape in ('disjoint','shared INC','conflict'):merges+=b.merge_tests(n,shape)
 b.SMT=orig
 for n in (1200,3600):
  es=[b.Event(j,((0,b.INC if j<n//2 else b.READ,1),)) for j in range(n)]
  for k in ('chain','mmr'):
   vs=[b.run(k,es,60)[0] for _ in range(3)];rows.append({'workload':'large phase change','n':n,'batch':60,'tree':'not applicable','kind':k,**{x:statistics.median(v[x] for v in vs) for x in vs[0]},'samples_s':[v['seconds'] for v in vs]})
 print(json.dumps({'canonical_map_check':True,'invariance':inv,'updates':rows,'merges':merges,'merge_continuation_verified':True},indent=2))
if __name__=='__main__':main()
