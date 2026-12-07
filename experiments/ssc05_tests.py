"""SSC 0.5 executable research checks. Python 3.10+, standard library only.
Not a production engine or proof system. Run: python ssc05_tests.py > results.json
"""
import itertools as it, random, hashlib, json, math, time, platform
from dataclasses import dataclass
SEED=20261207
C=b'SSC-0.5-reference'
def H(tag,*args):
    return hashlib.sha384(b''.join(len(x).to_bytes(4,'big')+x for x in (C,tag,*args))).digest()
def enc(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def capacity():
    # Exhaust all labeled size-3 tables with identity 0.
    assoc=swap=ob=0
    for entries in it.product(range(3),repeat=4):
        t=((0,1,2),(1,*entries[:2]),(2,*entries[2:]))
        if all(t[t[a][b]][c]==t[a][t[b][c]] for a,b,c in it.product(range(3),repeat=3)):
            assoc+=1; swap+=t[1][2]!=t[2][1]
    # Local states: empty, x, y, xy, yx. Products in S3, left-zero,
    # left regular band and extraspecial group, respectively.
    P=[(),(0,),(1,),(0,1),(1,0)]
    def perm_mul(a,b): return tuple(a[b[i]] for i in range(3))
    def s3(w):
        p=(0,1,2)
        for x in w:p=perm_mul(p,[(1,0,2),(0,2,1)][x])
        return p
    rows=[]
    for m in range(1,6):
        stats={k:[set(),{},0] for k in ('L','LRB','S3','extraspecial')}
        for w in it.product(P,repeat=m):
            support=tuple(tuple(sorted(v)) for v in w)
            z=sum(v==(1,0) for v in w)%2
            vals={'L':tuple(v[:1] for v in w),'LRB':w,'S3':tuple(s3(v) for v in w),
                  'extraspecial':(tuple((0 in v,1 in v) for v in w),z)}
            for k,v in vals.items():
                seen,by,coll=stats[k];seen.add(v); pair=(support,v)
                if pair in by:stats[k][2]+=1
                by[pair]=w
        row={'m':m,'traces':5**m,'structures':{k:{'images':len(v[0]),'order_binding_duplicate_images':v[2]} for k,v in stats.items()}}
        assert row['structures']['L']['images']==3**m and not row['structures']['L']['order_binding_duplicate_images']
        assert row['structures']['LRB']['images']==row['structures']['S3']['images']==5**m
        assert row['structures']['extraspecial']['order_binding_duplicate_images']>0 if m>1 else row['structures']['extraspecial']['order_binding_duplicate_images']==0
        rows.append(row)
    return {'size3_identity_tables':81,'associative_tables':assoc,'noncommuting_designated_pairs':swap,'rows':rows}

def graph_checks():
    # For every labeled graph on 0..5 vertices, compare permutation orientations
    # with independent enumeration of all orientations and a DAG test.
    def acyclic(n, edges, bits):
        out=[[] for _ in range(n)];deg=[0]*n
        for j,(a,b) in enumerate(edges):
            if bits>>j&1:a,b=b,a
            out[a].append(b);deg[b]+=1
        q=[i for i in range(n) if deg[i]==0];count=0
        while q:
            a=q.pop();count+=1
            for b in out[a]:
                deg[b]-=1
                if deg[b]==0:q.append(b)
        return count==n
    checked=0; orientations=0; subset_counts=0; totals={}
    for n in range(6):
        es=list(it.combinations(range(n),2));perms=list(it.permutations(range(n)))
        pos=[{x:i for i,x in enumerate(w)} for w in perms]
        for mask in range(1<<len(es)):
            e=[x for i,x in enumerate(es) if mask>>i&1]
            observed={sum((p[a]>p[b])<<i for i,(a,b) in enumerate(e)) for p in pos}
            expected={v for v in range(1<<len(e)) if acyclic(n,e,v)}
            assert observed==expected;checked+=1;orientations+=len(expected)
            if n<=4:
                total=0; bywords=set()
                for sub in range(1<<n):
                    s=tuple(i for i in range(n) if sub>>i&1);se=[(a,b) for a,b in e if a in s and b in s]
                    remap={a:i for i,a in enumerate(s)}
                    total+=sum(acyclic(len(s),[(remap[a],remap[b]) for a,b in se],v) for v in range(1<<len(se)))
                    for w in it.permutations(s):
                        p={a:i for i,a in enumerate(w)};bywords.add((s,tuple(p[a]>p[b] for a,b in se)))
                assert total==len(bywords);subset_counts+=1
        totals[n]=checked
    return {'graphs_checked':checked,'acyclic_orientations_total':orientations,'all_subset_count_checks':subset_counts}

# Canonical fixed-depth sparse Merkle map. Node = digest, left, right; leaf payload at depth 256.
DEPTH=256
EMPTY=[b'']*(DEPTH+1);EMPTY[-1]=H(b'empty-leaf')
for d in reversed(range(DEPTH)):EMPTY[d]=H(b'node',EMPTY[d+1],EMPTY[d+1])
def digest(t,d):return EMPTY[d] if t is None else t[0]
def key(k):return int.from_bytes(H(b'key',k.encode())[:32],'big')
def tree(items):
    indexed={key(k):v for k,v in items.items()};assert len(indexed)==len(items)
    def build(xs,d):
        if not xs:return None
        if d==DEPTH:
            assert len(xs)==1
            k,v=xs[0];return (H(b'leaf',k.to_bytes(32,'big'),v),v)
        l=[];r=[]
        for k,v in xs:(r if k>>(DEPTH-1-d)&1 else l).append((k,v))
        a,b=build(l,d+1),build(r,d+1)
        return H(b'node',digest(a,d+1),digest(b,d+1)),a,b
    return build(list(indexed.items()),0)
def diff(a,b,d=0):
    if digest(a,d)==digest(b,d):return ('=',digest(a,d))
    if d==DEPTH:return ('L',None if a is None else a[1],None if b is None else b[1])
    return ('B',diff(None if a is None else a[1],None if b is None else b[1],d+1),diff(None if a is None else a[2],None if b is None else b[2],d+1))
def verify_diff(w,r0,r1):
    changes={};counts=[0,0,0]
    def walk(w,d,k):
        if w[0]=='=':
            assert len(w[1])==48;counts[0]+=1;return w[1],w[1]
        if w[0]=='L':
            assert d==DEPTH and w[1]!=w[2];counts[1]+=1;changes[k]=(w[1],w[2]);return tuple(EMPTY[d] if v is None else H(b'leaf',k.to_bytes(32,'big'),v) for v in w[1:])
        assert w[0]=='B' and d<DEPTH;counts[2]+=1
        a,b=walk(w[1],d+1,k<<1),walk(w[2],d+1,k<<1|1)
        return H(b'node',a[0],b[0]),H(b'node',a[1],b[1])
    assert walk(w,0,0)==(r0,r1)
    return changes,counts

@dataclass(frozen=True)
class Event:
    id:int
    ops:tuple # sorted (key, mode, argument)
    def body(self):return H(b'body',enc([self.id,self.ops]))
    def fp(self):return {**{k:m for k,m,v in self.ops},f'id/{self.id}':'CREATE'}
SC={'INC','READ'}
def compatible(p,q):return all(p[k]==q[k] and p[k] in SC for k in p.keys()&q.keys())
def group_root(s):return H(b'group-set',*sorted(s)) # flat set commitment, NOT an SMT

def cell0(k):return H(b'genesis',k.encode()),'',frozenset()
def close(cell):
    c,m,s=cell;return H(b'close',c,m.encode(),group_root(s)) if s else c
def cell_bytes(cell):
    c,m,s=cell;return H(b'cell',c,m.encode(),group_root(s))
def empty():return ({},{},{}) # values, cells, per-event observable receipts

def apply(snapshot,e):
    vals,cells,receipts=map(dict,snapshot);fp=e.fp();assert f'id/{e.id}' not in cells
    assert len(e.ops)==len({k for k,m,v in e.ops}) and all(k.startswith('app/') and m in SC|{'WRITE'} for k,m,v in e.ops)
    pred={};join={};effects=[];out=[]
    for k,m in sorted(fp.items()):
        c,old,s=cells.get(k,cell0(k));join[k]=bool(s) and old==m and m in SC;pred[k]=c if join[k] else close((c,old,s))
    for k,m,v in e.ops:
        if m=='READ':out.append((k,vals.get(k,0)))
        elif m=='INC':vals[k]=vals.get(k,0)+v;effects.append((k,m,v))
        elif m=='WRITE':vals[k]=v;effects.append((k,m,v))
    h=H(b'event',e.body(),*(H(b'pred',k.encode(),v) for k,v in sorted(pred.items())),enc(effects),enc(out))
    for k,m in fp.items():
        c,old,s=cells.get(k,cell0(k));cells[k]=(pred[k],m,s|{h} if join[k] else frozenset({h}))
    receipts[e.id]=tuple(out);return vals,cells,receipts

def fold(base,es):
    for e in es:base=apply(base,e)
    return base

def classify(base,p,q):
    changed=lambda a,b:{k for k in b if a.get(k)!=b[k]}
    b=base[1];l=p[1];r=q[1];lp=changed(b,l);rq=changed(b,r)
    def kind(k,c):
        z= b.get(k,cell0(k));old,m,s=z;nc,nm,ns=c
        if s and m in SC and nc==old and nm==m and s<ns:return 'join'
        if nc==close(z) and nm in SC and ns and (not s or m!=nm):return 'open'
        return None
    for k in lp&rq:
        a,c=l[k],r[k];t=kind(k,a)
        if not t or kind(k,c)!=t or a[:2]!=c[:2]:return None
        if (a[2]-b.get(k,cell0(k))[2])&(c[2]-b.get(k,cell0(k))[2]):return None
    return lp,rq

def merge(base,p,q,ep,eq):
    c=classify(base,p,q)
    if c is None:return None
    lp,rq=c;values,cells,receipts=map(dict,base)
    for k in lp|rq:
        if k in lp&rq:
            a,b=p[1][k],q[1][k];cells[k]=(a[0],a[1],a[2]|b[2]);m=a[1]
            if m=='INC':values[k]=base[0].get(k,0)+sum(v for e in ep+eq for kk,mm,v in e.ops if kk==k and mm=='INC')
        else:
            branch=p if k in lp else q;cells[k]=branch[1][k]
            if k in branch[0]:values[k]=branch[0][k]
    receipts.update(p[2]);receipts.update(q[2]);return values,cells,receipts

def frontier_checks():
    rng=random.Random(SEED);swaps=0;accept=0;rejected=0;proofs=0;tamper=0;leaves=0;nodes=0
    def gen(i):
        ks=sorted(rng.sample(range(8),rng.randint(1,3)));return Event(i,tuple((f'app/{k}',rng.choice(('READ','INC','WRITE')),rng.randint(-5,5)) for k in ks))
    for t in range(600):
        es=[gen(i) for i in range(8)];a=fold(empty(),es)
        for i in range(7):
            if compatible(es[i].fp(),es[i+1].fp()):
                assert a==fold(empty(),es[:i]+[es[i+1],es[i]]+es[i+2:]);swaps+=1
    for t in range(1000):
        base=fold(empty(),[gen(i) for i in range(rng.randint(0,3))]);ep=[gen(i) for i in range(10,10+rng.randint(1,4))];eq=[gen(i) for i in range(20,20+rng.randint(1,4))]
        p,q=fold(base,ep),fold(base,eq);m=merge(base,p,q,ep,eq);expected=all(compatible(a.fp(),b.fp()) for a in ep for b in eq)
        assert (m is not None)==expected
        if expected:
            accept+=1;assert m==fold(p,eq)==fold(q,ep)
        else:rejected+=1
        if t<100:
            maps=[{k:cell_bytes(v) for k,v in s[1].items()} for s in (base,p,q)]
            trees=list(map(tree,maps));root=[digest(z,0) for z in trees]
            for j in (1,2):
                w=diff(trees[0],trees[j]);changes,cnt=verify_diff(w,root[0],root[j]);expected_diff={key(k):(maps[0].get(k),maps[j].get(k)) for k in maps[0].keys()|maps[j].keys() if maps[0].get(k)!=maps[j].get(k)}
                assert changes==expected_diff;proofs+=1;leaves+=cnt[1];nodes+=cnt[2]
                try:verify_diff(('=',root[0]),root[0],root[j]);raise RuntimeError('omission accepted')
                except AssertionError:tamper+=1
    # Replay: same ID, even changed body. Both must fail.
    e=Event(99,(('app/0','INC',1),));p=fold(empty(),[e]);replay=0
    for x in (e,Event(99,(('app/0','WRITE',5),))):
        try:apply(p,x);raise RuntimeError('replay accepted')
        except AssertionError:replay+=1
    assert merge(empty(),p,p,[e],[e]) is None
    return {'histories':600,'independent_adjacent_swaps':swaps,'branch_pairs':1000,'compatible':accept,'incompatible':rejected,'verified_complete_diff_proofs':proofs,'omission_attacks_rejected':tamper,'changed_leaves_in_proofs':leaves,'expanded_internal_nodes':nodes,'replay_attempts_rejected':replay,'same_branch_merge_rejected':True}

def c2_checks():
    rng=random.Random(SEED);q=31;d=3
    def vadd(a,b):return tuple((x+y)%q for x,y in zip(a,b))
    def sig(vs):
        a=(0,)*d;A=[0]*(d*d)
        for v in vs:
            A=[(A[i*d+j]+a[i]*v[j])%q for i in range(d) for j in range(d)];a=vadd(a,v)
        return a,tuple(A)
    succ=0;example=None
    for t in range(60):
        vs=[tuple(rng.randrange(q) for _ in range(d)) for _ in range(20)]
        def sums(start):
            out={}
            for mask in range(1,1<<9):
                ids=tuple(start+i for i in range(9) if mask>>i&1);a=tuple(sum(vs[i][j] for i in ids)%q for j in range(d));out[a]=ids
            return out
        a,b=sums(1),sums(10);match=a.keys()&b.keys()
        if match:
            v=min(match);p=a[v];r=b[v];w1=(0,)+p+r+(19,);w2=(0,)+r+p+(19,);assert w1!=w2 and sig([vs[i] for i in w1])==sig([vs[i] for i in w2]);succ+=1
            if example is None:example={'vectors':vs,'history1':w1,'history2':w2,'signature':sig([vs[i] for i in w1])}
    return {'q':q,'d':d,'trials':60,'subsets_per_pool':511,'successful_block_swaps':succ,'example':example}

if __name__=='__main__':
    t=time.perf_counter();res={'seed':SEED,'python':platform.python_version(),'capacity':capacity(),'graphs':graph_checks(),'frontier':frontier_checks(),'c2':c2_checks()};res['wall_seconds']=round(time.perf_counter()-t,3);print(json.dumps(res,indent=2))
