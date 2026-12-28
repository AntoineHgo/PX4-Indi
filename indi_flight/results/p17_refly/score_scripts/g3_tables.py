# Why: G3 ac424d5c20 tables (items, item 4 guard, item 5 per draw, seeds, validity) vs v5 and the PID reference. Reads build/ only.
# Run: /usr/bin/python3 indi_flight/results/p17_refly/score_scripts/g3_tables.py
import json,os,glob,collections,sys
sys.path.insert(0,'/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench')
import g3p6_tally as T
os.chdir('/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build')
def rows(d): return {r['idx']:r for r in T.build(T.collect(d))}
now=rows('p17_refly/g3_score/b150'); v5=rows('p16_refly/g3b_score/b150'); pid=rows('g3p6/p98_pid')
I=T.ITEMS[:5]
PL={I[0]:[],I[1]:[21,75,76,105,107,120,143],I[2]:[21],I[3]:list(range(150)),I[4]:[76,143,147]}
for i,r in pid.items():
    for it in I:
        x=r['k2']['items'][it]
        if (x=='F')!=(i in PL[it]) and x!='NR': print('PIDjson mismatch',i,it,x)
print('PIDrows',len(pid),'key dis now',[(i,it) for i,r in now.items() for it in I if r['agree'][it]=='N'],'v5dis',[(i,it) for i,r in v5.items() for it in I if r['agree'][it]=='N'])
for k in ('k1','k2'):
  for it in I:
    s=[(i,r[k]['items'][it]) for i,r in now.items() if r[k]]
    F=[i for i,x in s if x=='F']; PF=PL[it]
    only=[i for i in F if i not in PF]
    PO=[i for i,x in s if x=='P' and i in PF]
    v=[i for i,r in v5.items() if r[k] and r[k]['items'][it]=='F']
    print(k,it,'INDI',sum(x=='P' for _,x in s),len(F),'PID',len(PF),'only',len(only),only,'PIDonly',len(PO),PO if len(PO)<12 else '','v5F',v)
ch=[]
for i in now:
    for it in I:
        for k in ('k1','k2'):
            a=(v5.get(i) or {}).get(k); b=now[i][k]
            av=a['items'][it] if a else 'none'; bv=b['items'][it] if b else 'none'
            if av!=bv: ch.append((i,it,k,av,bv))
print('changed',ch)
def K(d,i,k):
    g=glob.glob(f'{d}/checks/run_{i:03d}_*.key{k}.json'); return json.load(open(g[0])) if g else None
def i5(d,i):
    if d=='g3p6/p98_pid':
        e=K(d,i,2)['item5_recovery']['events'][0]; return dict(k2=round(e['max_pos_err_m'],3),tb=round(e['t_back_s'],3),p=K(d,i,2)['item5_recovery']['pass'])
    if i==93 and d==D['v5']: d='p16_refly/g3b'  # re-flown draw 93 (RC1.md of v5)
    a=K(d,i,1); b=K(d,i,2)
    if not b or not a or 'item5_recovery' not in b or not isinstance(b['item5_recovery'],dict) or not b['item5_recovery'].get('events'): return None
    e=b['item5_recovery']['events'][0]; f=a['item5_recovery']['events'][0]; g=(b['item5_recovery']['events']+[None])[1]
    return dict(k2=round(e['max_pos_err_m'],3),k1=round(f['max_quiet_err'],3),tb=round(e['t_back_s'],3),B=e['pass_b'],p=b['item5_recovery']['pass'],gust=g['pass'] if g else None,bpos=round(e['b_max_pos_err_m'],3))
D={'now':'p17_refly/g3_score/b150','v5':'p16_refly/g3b_score/b150','pid':'g3p6/p98_pid','v4':'q67_score/b150','first':'p16_refly/g3_score/b150'}
u=sorted({i for r in (now,v5) for i,x in r.items() for k in ('k1','k2') if x[k] and x[k]['items'][I[4]]=='F'})
for n,d in D.items(): print(n,d,os.path.isdir(d+'/checks'))
for i in u:
    rj=json.load(open(glob.glob(f'p17_refly/g3/run_{i:03d}_*.json')[0]))
    fl=[x for x in ('tel_dropout','tel_loss','tel_frozen') if rj['applied'][x].get('on',True)]
    a=rj['applied']
    print(i,fl,'tau',a['tau_scale']['value'],'dly',a['loop_delay']['act_ms'],{n:i5(d,i) for n,d in D.items()})
print('item4')
for i,r in now.items():
    if r['k1'] and (r['k1']['items'][I[3]]=='F' or r['k2']['items'][I[3]]=='F'):
        o=[]
        for n in ('now','pid','v5'):
            b=K(D[n],i,2)['item4_tracking'];a=(K(D[n],i,1) or {}).get('item4_tracking') or {'horizontal_rms_m':{'value':0}}
            o.append((n,round(a['horizontal_rms_m']['value'],3),round(b['horiz_rms_m'],3),round(b['vert_rms_m'],3),b['pass']))
        rj=json.load(open(glob.glob(f'p17_refly/g3/run_{i:03d}_*.json')[0]))
        print(i,o,[x for x in ('tel_dropout','tel_loss','tel_frozen') if rj['applied'][x].get('on',True)])
# validity
dt={}; inv=[]; ss=[]
for f in sorted(glob.glob('p17_refly/g3/run_*.json')):
    i=int(f.split('run_')[1].split('_')[0]); b=K(D['now'],i,2); j=json.load(open(f))
    if not b or b.get('invalid'): inv.append((i,b and b.get('error','')[:80]))
    else: dt[i]=b.get('max_dt_s')
    for n in ('pid',):
        p=glob.glob(f'g3p6/p98_pid/run_{i:03d}_*.json')
        if p and json.load(open(p[0]))['sampler_seed']!=j['sampler_seed']: ss.append(i)
    if i in (93,):print('93',j['exit_status'])
print('invalid',inv,'seedmismatch',ss)
print('maxdt top',sorted(((round(v,5),i) for i,v in dt.items() if v),reverse=True)[:10])
print('early now',sorted(i for i,r in now.items() if glob.glob(f'p17_refly/g3/run_{i:03d}_*.ulg') and i not in(75,76,143))==sorted(i for i in v5 if (json.load(open(glob.glob(f'p16_refly/g3b/run_{i:03d}_*.json')[0])).get('g3_timeline') or {}).get('early_exit')))
def mm(d,i,k):
    b=K(d,i,2); 
    return b['item1_loc']['tilt_max_deg'],b['item1_loc']['excursion_m'],b['item1_loc']['drop_m']
ee=[i for i in now if now[i]['k2'] and now[i]['k2']['items'][I[1]] not in 'PF' and i not in(75,76,143)]
for k in (1,2):
    L=[K(D['now'],i,k)['item1_loc'] for i in ee]
    for q in ('tilt_max_deg','height_drop_m','drop_m','horizontal_excursion_m','excursion_m','ground_contact','nan'):
        if q in L[0]: print('ee key',k,q,min(x[q] for x in L),max(x[q] for x in L))

# Spread v5 -> this freeze, item 5 (key 2 and key 1), all draws scored on item 5 in both.
import statistics as st
for key in ('k2','k1'):
    d={}
    for i in now:
        x=i5(D['now'],i); y=i5(D['v5'],i)
        if x and y: d[i]=x[key]-y[key]
    ab=[abs(v) for v in d.values()]
    print('spread',key,'n',len(d),'median|d|',round(st.median(ab),4),'max|d|',round(max(ab),4),'median d',round(st.median(d.values()),4),
          'up',sum(v>0 for v in d.values()),'top',[(i,round(v,3)) for i,v in sorted(d.items(),key=lambda t:-abs(t[1]))[:10]],
          'n>0.05',sum(a>0.05 for a in ab),'n>0.1',sum(a>0.1 for a in ab))
B=[(i,i5(D['now'],i)) for i in now]; B=[(i,x) for i,x in B if x]
print('partB fails',[i for i,x in B if not x['B']],'b_pos range',min(x['bpos'] for i,x in B),max(x['bpos'] for i,x in B),'gust fails',[i for i,x in B if x['gust'] is False])
print('keydiff max',max(abs(x['k1']-x['k2']) for i,x in B))
# corner values, binary sha, exit status
shas={}; 
for f in sorted(glob.glob('p17_refly/g3/run_*.json')):
    j=json.load(open(f)); shas.setdefault((j.get('binary_sha256') or 'none')[:8],[]).append(j['run_index'])
    if j['exit_status']!='ok': print('exit',j['run_index'],j['exit_status'],j.get('error'))
print('sha',{k:len(v) for k,v in shas.items()},'jsons',len(glob.glob('p17_refly/g3/run_*.json')))
for i in u:
    j=json.load(open(glob.glob(f'p17_refly/g3/run_{i:03d}_*.json')[0])); a=j['applied']
    print('corner',i,j['kind'],'wm',a.get('weak_motor'),'tau',a['tau_scale']['value'],a['loop_delay'])
