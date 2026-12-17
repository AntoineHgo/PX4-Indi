import json,re,glob,os,sys
S='build/r3f_688d/score'; P='indi_flight/results/p12_refly/g2g4'
def p98rows(fn,sec_hdr=None):
    rows={}
    for l in open(fn):
        if l.startswith('|') and not l.startswith('|---'):
            c=[x.strip() for x in l.strip().strip('|').split('|')]
            rows.setdefault(c[0],c)
    return rows
def f(x,n=2): return 'n/a' if x is None else f'{x:.{n}f}'
# ---------- R2
p=p98rows(P+'/SCORES_R2_G2ACCEL.md')
cells=sorted([os.path.basename(x)[6:-5] for x in glob.glob(S+'/r2/accel_*.json')],key=lambda n:(n[len('indi_g2accel_')],n))
out=[];npass={'xy':0,'z':0};ntot={'xy':0,'z':0};worst={}
for run in sorted(os.path.basename(x)[6:-5] for x in glob.glob(S+'/r2/accel_*.json')):
    ax=run.split('_')[2]; short=run.replace('indi_g2accel_','')
    d=json.load(open(f'{S}/r2/accel_{run}.json'))['axes'][ax]
    gm=min(d['gm_db'],d['plateau_gm_db']) if d.get('plateau_gm_db') is not None else d['gm_db']
    ok=d['valid'] and d['pass']
    v='PASS' if ok else ('INVALID' if not d['valid'] else 'FAIL')
    g='xy' if ax!='z' else 'z'; ntot[g]+=1; npass[g]+=ok
    worst.setdefault(g,[]).append((d['pm_deg'],gm,d['dm_s']*1e3,short,v))
    fl='; '.join(x[:110] for x in d.get('flags',[])) if isinstance(d.get('flags'),list) else ''
    xc=d['xcheck']; xcs=f"{xc['worst_mag_db']:.2f} / {xc['worst_phase_deg']:.1f}"
    q=p.get(short); pv=f"{q[2]} / {q[3].split()[0]} / {q[4]}" if q else "n/a"
    out.append(f"| {short} | {d['valid']} | {d['pm_deg']:.2f} | {gm:.2f} ({d['gm_db']:.2f}/{d['plateau_gm_db']:.2f}) | {d['dm_s']*1e3:.1f} | {xcs} | {v} | {'xcheck breach '+str(len(xc.get('per_bin_breach_bins',[])))+' bin(s)' if xc.get('per_bin_breach') else 'none'}{'; '+fl if not ok else ''} | {pv} |")
open(S+'/r2_table.md','w').write('\n'.join(out)+'\n')
for g in worst:
    w=worst[g]; print('R2',g,npass[g],'/',ntot[g],'minPM',min(w)[:4],'minGM',min(w,key=lambda t:t[1])[1:4],'minDM',min(w,key=lambda t:t[2])[2:4])
# ---------- R4
p=p98rows(P+'/SCORES_R4_G2RATE.md')
out=[];tl={}
def holes(run):
    t=open(f'{S}/r4/rate_holes_{run}.stdout').read()
    bad=[]
    for l in t.splitlines():
        m=re.match(r'(\S+)\s+(\S+)\s+([\d.]+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(FAIL)$',l)
        if m: bad.append(f'{m[1]} ({m[2]}, {m[4]} hole(s), max {float(m[7]):.0f} ms)')
    return 'PASS' if 'OVERALL PASS' in t else ('FAIL: '+', '.join(bad) if bad else 'FAIL (see stdout)')
runs=sorted(os.path.basename(x)[len('rate_k1_'):-5] for x in glob.glob(S+'/r4/rate_k1_*.json'))
order=lambda r:(r.split('_')[2],-int(re.search(r'(\d+)hz',r)[1]),r)
for run in sorted(runs,key=order):
    ax=run.split('_')[2]; short=run.replace('indi_g2rate_','')
    k1=json.load(open(f'{S}/r4/rate_k1_{run}.json')); k2=json.load(open(f'{S}/r4/rate_k2_{run}.json'))[0]
    ok=k1['valid'] and k1['pass'] and k2['valid'] and k2['pass']
    h=holes(run)
    q=p.get(short); pv=f"{q[1]} / {q[2]} / {q[3]}" if q else 'n/a'
    tl.setdefault(ax,[]).append((k1['pm_deg'],k1['gm_db'],k1['dm_s']*1e3,short,ok,h=='PASS'))
    out.append(f"| {short} | {k1['pm_deg']:.2f} | {k1['gm_db']:.2f} | {k1['dm_s']*1e3:.1f} | {k2['pm']:.2f} | {k2['gm']:.2f} | {k2['dm_ms']:.1f} | {k1['valid']}/{k2['valid']} | {'PASS' if ok else ('INVALID' if not (k1['valid'] and k2['valid']) else 'FAIL')} | {h} | {pv} |")
open(S+'/r4_table.md','w').write('\n'.join(out)+'\n')
for ax,w in tl.items(): print('R4',ax,sum(x[4] for x in w),'/',len(w),'hole pass',sum(x[5] for x in w),'minPM',min(w)[:4],'minGM',min(w,key=lambda t:t[1])[1::2][:2],'minDM',min(w,key=lambda t:t[2])[2:4])
# ---------- G4
pc={}
for l in open(P+'/SCORES_R3_G4.md'):
    if l.startswith('| indi_g4') and 'PASS' in l and ('no |' in l or 'yes |' in l):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if len(c)==8: pc[c[0]]=[c[0],c[1]]
p=p98rows(P+'/SCORES_R3_G4.md')
lim={'hover':{'quiet':(1,3,.004,0),'typical':(1.5,4,.006,0),'harsh':(3,6,.012,.001)},'cruise':{'quiet':(1.5,None,.006,0),'typical':(2.25,None,.009,0),'harsh':(4.5,None,.018,.001)}}
out=[];ch=[];npass=[0,0];nch=[0,0];hov_flag=0;marg=[]
for sc in ('hover','cruise'):
  for pr in ('quiet','typical','harsh'):
    for s in (1,2,3):
        N=f'indi_g4_{sc}_{pr}_s{s}'; L=lim[sc][pr]
        a=json.load(open(f'{S}/r3/g4m_{N}.json')); b=json.load(open(f'{S}/r3/g4m2_{N}.json'))
        k1=(a['R20']['mean_pct_hover'],a['R4']['mean_pct_hover'],a['C20']['mean'],a['clip_fraction'])
        k2=(b['R20_pct'],b['R4_pct'],b['C20'],b['clip_frac'])
        def v(k): return 'PASS' if k[0]<=L[0] and (L[1] is None or k[1]<=L[1]) and k[2]<=L[2] and k[3]<=L[3] else 'FAIL'
        v1,v2=v(k1),v(k2); npass[0]+=v1=='PASS'; npass[1]+=v2=='PASS'
        marg.append((k1[0]/L[0],k1[2]/L[2],N))
        q=p.get(N); pv=f"{q[2]} / {q[3]} / {q[4]} ({q[10]})" if q else 'n/a'
        lims=f"{L[0]} / {L[1] if L[1] is not None else '-'} / {L[2]} / {L[3]}"
        out.append(f"| {N} | {lims} | {k1[0]:.4g} | {k1[1]:.4g} | {k1[2]:.3g} | {k1[3]:g} | {k2[0]:.4g} | {k2[1]:.4g} | {k2[2]:.3g} | {k2[3]:g} | {v1} | {v2} | {pv} |")
        pq=(pc.get(N) or ['','no'])[1]
        t1=open(f'{S}/r3/chat1_{N}.md').read() if os.path.exists(f'{S}/r3/chat1_{N}.md') else ''
        o1=open(f'{S}/r3/chat1_{N}.out').read(); o2=json.loads(open(f'{S}/r3/chat2_{N}.out').read().strip().splitlines()[0])
        c1=[x.strip() for x in o1.strip().strip('|').split('|')]
        f1='CHATTER' in c1[4]; f2=bool(o2.get('chatter'))
        w=o2.get('worst') or {}
        l1=c1[7] if len(c1)>7 else ''
        ch.append(f"| {N} | {'yes' if f1 else 'no'} | {l1 if f1 else 0} | {'yes' if f2 else 'no'} | {w.get('f_hz','-')} Hz, ratio {w.get('ratio',0):.0f}, rms {w.get('rms',0):.2e}, motors {','.join(o2.get('chatter',[])) or '-'} | {'PASS with stated limit' if f1 and sc=='cruise' else ('FAIL' if f1 else 'PASS (no flag)')} | {'PASS with stated limit' if f2 and sc=='cruise' else ('FAIL' if f2 else 'PASS (no flag)')} | {pq} |")
        if sc=='hover' and (f1 or f2): hov_flag+=1
        nch[0]+= not (f1 and sc=='hover'); nch[1]+= not (f2 and sc=='hover')
open(S+'/r3_prof.md','w').write('\n'.join(out)+'\n'); open(S+'/r3_chat.md','w').write('\n'.join(ch)+'\n')
print('G4 profiles pass k1,k2',npass,'chatter nonhover-fail',nch,'hover flagged',hov_flag)
print('worst R20 ratio',max(marg)[:3],'worst C20 ratio',max(marg,key=lambda t:t[1]))
