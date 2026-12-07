#!/usr/bin/env python3
"""SSC 0.5a: SMT proof obligations + bounded concrete transcript checks.
No third-party Python dependencies; needs system libz3. Not a full proof assistant formalization.
"""
import ctypes as C, ctypes.util, itertools as it, hashlib, json, time, random, re
from collections import defaultdict
from pathlib import Path
Z=C.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
Z.Z3_mk_config.restype=C.c_void_p
Z.Z3_del_config.argtypes=[C.c_void_p]
Z.Z3_mk_context.argtypes=[C.c_void_p];Z.Z3_mk_context.restype=C.c_void_p
Z.Z3_del_context.argtypes=[C.c_void_p]
Z.Z3_eval_smtlib2_string.argtypes=[C.c_void_p,C.c_char_p];Z.Z3_eval_smtlib2_string.restype=C.c_char_p
Z.Z3_get_full_version.restype=C.c_char_p
outdir=Path(__file__).resolve().parent
(outdir/'smt').mkdir(exist_ok=True)
def check(name,body):
    s='(set-option :timeout 15000)\n'+body+'\n(check-sat)\n'
    (outdir/'smt'/f'{name}.smt2').write_text(s)
    conf=Z.Z3_mk_config();ctx=Z.Z3_mk_context(conf);Z.Z3_del_config(conf)
    try: ans=Z.Z3_eval_smtlib2_string(ctx,s.encode()).decode().strip()
    finally:Z.Z3_del_context(ctx)
    print(name,ans,flush=True)
    if ans not in ('sat','unsat','unknown'):raise ValueError(ans)
    return ans

def obligations():
    # All obligations assert the negation of the desired property.
    common='''(declare-sort Digest 0)
(declare-sort Body 0)
(declare-sort Mode 0)
(declare-sort Key 0)
(declare-datatypes () ((Input (genesis (gkey Key)) (group (gk Key) (prev Digest) (gm Mode) (gs Digest)) (cell (ck Key) (cc Digest) (cm Mode) (cs Digest)) (node (left Digest) (right Digest)) (present (pk Key) (pv Digest)) absent (body (bodyValue Body)) (event (eb Digest) (pred Digest) (eff Digest) (receipt Digest)) (setroot (members (Array Digest Bool))))))
(declare-fun H (Input) Digest)
'''
    # Explicit local injectivity on evaluated preimages, not global injectivity.
    def local(name,decl,a,b,neg):
        return check(name,common+decl+f'\n(assert (= (H {a}) (H {b})))\n(assert (=> (= (H {a}) (H {b})) (= {a} {b})))\n(assert {neg})')
    R={}
    R['merkle_node']=local('merkle_node','(declare-const a Digest)(declare-const b Digest)(declare-const c Digest)(declare-const d Digest)','(node a b)','(node c d)','(or (distinct a c) (distinct b d))')
    R['leaf_presence']=local('leaf_presence','(declare-const k Key)(declare-const v Digest)','(present k v)','absent','true')
    R['leaf_value']=local('leaf_value','(declare-const k Key)(declare-const l Key)(declare-const v Digest)(declare-const w Digest)','(present k v)','(present l w)','(or (distinct k l) (distinct v w))')
    decl='(declare-const k Key)(declare-const a Digest)(declare-const b Digest)(declare-const m Mode)(declare-const n Mode)(declare-const s Digest)(declare-const t Digest)'
    R['cell_fields']=local('cell_fields',decl,'(cell k a m s)','(cell k b n t)','(or (distinct a b) (distinct m n) (distinct s t))')
    R['chain_step']=local('chain_step',decl,'(group k a m s)','(group k b n t)','(or (distinct a b) (distinct m n) (distinct s t))')
    R['chain_anchor']=local('chain_anchor',decl,'(genesis k)','(group k a m s)','true')
    R['set_members']=local('set_members','(declare-const s (Array Digest Bool))(declare-const t (Array Digest Bool))','(setroot s)','(setroot t)','(distinct s t)')
    R['event_body']=check('event_body',common+'''(declare-const a Body)(declare-const b Body)(declare-const p Digest)(declare-const q Digest)(declare-const x Digest)(declare-const y Digest)(declare-const u Digest)(declare-const v Digest)
(assert (= (H (event (H (body a)) p x u)) (H (event (H (body b)) q y v))))
(assert (=> (= (H (event (H (body a)) p x u)) (H (event (H (body b)) q y v))) (= (event (H (body a)) p x u) (event (H (body b)) q y v))))
(assert (=> (= (H (body a)) (H (body b))) (= (body a) (body b))))
(assert (or (distinct a b) (distinct p q) (distinct x y) (distinct u v)))''')
    # Arbitrary (unbounded) member set, arbitrary digests, arbitrary old cell and mode.
    # Symbolic two-event diamond on a shared compatible resource. h_e and h_f
    # may depend on predecessor; other inputs are unchanged by semantic hypothesis.
    R['compatible_cell_diamond']=check('compatible_cell_diamond','''(declare-sort D 0)(declare-sort M 0)
(declare-const c D)(declare-const old M)(declare-const m M)(declare-const s (Array D Bool))
(declare-fun close (D M (Array D Bool)) D)(declare-fun eh (D) D)(declare-fun fh (D) D)
(define-fun empty () (Array D Bool) ((as const (Array D Bool)) false))
(define-fun j () Bool (and (distinct s empty) (= old m)))
(define-fun p () D (ite (or j (= s empty)) c (close c old s)))
(define-fun start () (Array D Bool) (ite j s empty))
(define-fun ef1 () (Array D Bool) (store start (eh p) true))
(define-fun fe1 () (Array D Bool) (store start (fh p) true))
(define-fun p2ef () D (ite (distinct ef1 empty) p (close p m ef1)))
(define-fun p2fe () D (ite (distinct fe1 empty) p (close p m fe1)))
(assert (or (distinct p p2ef) (distinct p p2fe) (distinct (store ef1 (fh p2ef) true) (store fe1 (eh p2fe) true))))''')
    # Negative control: allowing a conflicting pair to occupy the same group
    # must produce a countermodel to pair order preservation.
    def pair_order(negative=False):
        return '''(declare-const pe Int)(declare-const pf Int)(declare-const qe Int)(declare-const qf Int)
(declare-const ge Int)(declare-const gf Int)
(assert (< pe pf))(assert (< qf qe))
(assert (=> (< pe pf) (<= ge gf)))(assert (=> (< qf qe) (<= gf ge)))\n'''+('' if negative else '(assert (distinct ge gf))')
    R['conflict_orientation']=check('conflict_orientation',pair_order())
    R['event_visibility']=check('event_visibility','''(declare-sort K 0)(declare-const k K)(declare-const p Bool)(declare-const q Bool)(declare-fun footprint (K) Bool)(declare-fun seenP (K) Bool)(declare-fun seenQ (K) Bool)
(assert (footprint k))(assert p)(assert (not q))(assert (= (seenP k) (and p (footprint k))))(assert (= (seenQ k) (and q (footprint k))))(assert (= (seenP k) (seenQ k)))''')
    R['negative_control_missing_exclusivity']=check('negative_control_missing_exclusivity',pair_order(True))
    # Local branch diamond requires bidirectional enabledness, not only both-enabled.
    R['negative_control_enabledness']=check('negative_control_enabledness','''(declare-sort State 0)(declare-const x State)(declare-const y State)(declare-fun f (State) State)(declare-fun eEnabled (State) Bool)(declare-fun fEnabled (State) Bool)
(assert (= y (f x)))(assert (fEnabled x))(assert (not (eEnabled x)))(assert (eEnabled y))
(assert (=> (and (eEnabled x) (fEnabled x)) (eEnabled (f x))))''')
    return R

def bounded_projection(n=4,k=2):
    # Symbolic footprint and history schedules. Each event is either absent (-1)
    # or at a distinct slot. Each key is either absent (0), READ (1), INC (2),
    # exclusive WRITE (3), or a second exclusive mode (4).
    # Compute maximal group ranks by actually running normalization at each slot.
    # Same projection iff same visible event membership and per-key group ranks.
    lines=[]
    def declare(x,typ='Int'):lines.append(f'(declare-const {x} {typ})')
    def ass(x):lines.append(f'(assert {x})')
    def define(x,typ,v):lines.append(f'(define-fun {x} () {typ} {v})')
    def OR(xs):return '(or '+ ' '.join(xs)+')' if xs else 'false'
    def AND(xs):return '(and '+ ' '.join(xs)+')' if xs else 'true'
    for e in range(n):
        for key in range(k):
            a=f'm{e}_{key}';declare(a);ass(f'(and (<= 0 {a}) (<= {a} 4))')
        ass(OR([f'(> m{e}_{key} 0)' for key in range(k)]))
    for h in ('p','q'):
        for e in range(n):
            a=f'{h}{e}';declare(a);ass(f'(and (<= -1 {a}) (< {a} {n}))')
        for e,f in it.combinations(range(n),2):ass(f'(or (= {h}{e} -1) (= {h}{f} -1) (distinct {h}{e} {h}{f}))')
        for key in range(k):
            old='0';g='0'
            for t in range(n):
                mm='0'
                for e in range(n):mm=f'(ite (= {h}{e} {t}) m{e}_{key} {mm})'
                mmname=f'mode_{h}_{key}_{t}';define(mmname,'Int',mm)
                gname=f'group_{h}_{key}_{t}';define(gname,'Int',f'(ite (or (= {mmname} 0) (and (= {old} {mmname}) (or (= {mmname} 1) (= {mmname} 2)))) {g} (+ {g} 1))')
                oname=f'old_{h}_{key}_{t}';define(oname,'Int',f'(ite (= {mmname} 0) {old} {mmname})');old=oname;g=gname
            for e in range(n):
                rank='0'
                for t in range(n):rank=f'(ite (= {h}{e} {t}) group_{h}_{key}_{t} {rank})'
                define(f'rank_{h}_{e}_{key}','Int',f'(ite (= m{e}_{key} 0) 0 {rank})')
    proj=AND([f'(= rank_p_{e}_{key} rank_q_{e}_{key})' for e in range(n) for key in range(k)])
    same_support=AND([f'(= (= p{e} -1) (= q{e} -1))' for e in range(n)])
    pair=[]
    for e,f in it.combinations(range(n),2):
        dependent=OR([f'(and (> m{e}_{key} 0) (> m{f}_{key} 0) (not (and (= m{e}_{key} m{f}_{key}) (or (= m{e}_{key} 1) (= m{e}_{key} 2)))))' for key in range(k)])
        pair.append(f'(=> (and (>= p{e} 0) (>= p{f} 0) (>= q{e} 0) (>= q{f} 0) {dependent}) (= (< p{e} p{f}) (< q{e} q{f})))')
    trace=AND([same_support,*pair]);base='\n'.join(lines)
    def bv(s):
        s=re.sub(r'(?<=\s)(-?\d+)(?=[\s)])',lambda m: '#x'+format(int(m.group(1))%16,'x'),s)
        s=s.replace(' Int)', ' (_ BitVec 4))').replace(' Int ', ' (_ BitVec 4) ')
        for a,b in [('<=','bvsle'),('>=','bvsge'),('<','bvslt'),('>','bvsgt'),('+','bvadd')]:s=s.replace('('+a+' ','('+b+' ')
        return s
    return {f'projection_binding_{n}e_{k}k':check(f'projection_binding_{n}e_{k}k',bv(base+f'\n(assert {proj})\n(assert (not {trace}))')), f'projection_invariance_{n}e_{k}k':check(f'projection_invariance_{n}e_{k}k',bv(base+f'\n(assert {trace})\n(assert (not {proj}))'))}

def concrete():
    rng=random.Random(20261207);counts={}
    # Fresh implementation of 6.1.1; stable integer key positions, fixed depth 3;
    # event body includes id and footprint. No semantics claimed beyond fixed effects.
    def evalword(word,events,bits):
        T=defaultdict(set)
        def H(tag,*xs):
            # Canonical JSON typed fields in this restricted test domain.
            data=json.dumps([tag,'test-context',*xs],separators=(',',':'),sort_keys=True).encode()
            d=hashlib.sha384(data).hexdigest()[:bits//4];T[d].add(data);return d
        def S(k,ss):return H('SET',k,len(ss),sorted(ss))
        cells={}
        for i in word:
            fp=events[i];b=H('BODY',i,fp);pred=[];joins={}
            for k,m in fp:
                c,old,s=cells.get(k,(H('GENESIS',k),0,set()))
                join=bool(s) and old==m and m in (1,2);joins[k]=join
                p=c if join or not s else H('GROUP',k,c,old,S(k,s))
                pred.append((k,p))
            h=H('EVENT',b,pred,[],[])
            for (k,m),(_,p) in zip(fp,pred):
                cells[k]=(p,m,cells[k][2]|{h} if joins[k] else {h})
        leaves=[]
        for k in range(8):
            if k in cells:
                c,m,s=cells[k];leaves.append(H('PRESENT',k,H('CELL',k,c,m,S(k,s))))
            else:leaves.append(H('ABSENT'))
        while len(leaves)>1:leaves=[H('NODE',a,b) for a,b in zip(leaves[::2],leaves[1::2])]
        return leaves[0],T
    def trace(w,es):
        pos={e:i for i,e in enumerate(w)};dep=[]
        for a,b in it.combinations(sorted(w),2):
            x=dict(es[a]);y=dict(es[b]);conf=any(x[k]!=y[k] or x[k] not in (1,2) for k in x.keys()&y.keys())
            if conf:dep.append((a,b,pos[a]<pos[b]))
        return (tuple(sorted(w)),tuple(dep))
    words=[w for l in range(5) for w in it.permutations(range(4),l)]
    for bits in (384,8,4):
        n=defaultdict(int)
        for trial in range(24):
            # 4 application keys plus unique identity key for each event.
            es=[sorted([(k,rng.randint(1,3)) for k in rng.sample(range(4),rng.randint(1,3))]+[(4+i,4)]) for i in range(4)]
            # reset policy generator across digest profiles by using same seed per profile below.
            byroot=defaultdict(list);bytrace={}
            for w in words:
                r,t=evalword(w,es,bits);tr=trace(w,es);n['histories']+=1
                if tr in bytrace:
                    n['equivalence_checks']+=1
                    if bytrace[tr]!=r:n['invariance_failures']+=1
                bytrace[tr]=r
                for w0,t0,tr0 in byroot[r]:
                    if tr==tr0:continue
                    n['inequivalent_equal_root_pairs']+=1
                    # Every distinct preimage pair must be explicit in the two transcripts.
                    col=None
                    for d in sorted(t.keys()|t0.keys()):
                        v=sorted(t.get(d,set())|t0.get(d,set()))
                        if len(v)>1:col=(d,v[0],v[1]);break
                    if col:
                        d,a,b=col;assert a!=b and hashlib.sha384(a).hexdigest()[:bits//4]==hashlib.sha384(b).hexdigest()[:bits//4]==d
                        n['explicit_collisions_extracted']+=1
                        if 'example' not in counts and bits==8:counts['example']={'digest_bits':bits,'P':w0,'Q':w,'root':r,'collision_digest':d,'input1':a.decode(),'input2':b.decode()}
                    else:n['binding_failures']+=1
                byroot[r].append((w,t,tr))
        counts[str(bits)]={k:n[k] for k in ('histories','equivalence_checks','invariance_failures','inequivalent_equal_root_pairs','explicit_collisions_extracted','binding_failures')}
        rng.seed(20261207)
    return counts
if __name__=='__main__':
    r={'z3_version':Z.Z3_get_full_version().decode(),'smt':{**obligations(),**bounded_projection()},'concrete':concrete()}
    (outdir/'results.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
