# Why: telemetry-fault visibility scan of the 150 G3 logs (masks, error counts, exits). Writes build/p17_refly/g3_score/fault_scan.json.
# Run: PYTHONPATH=/tmp/p12_pydeps /usr/bin/python3 indi_flight/results/p17_refly/score_scripts/g3_fault_scan.py, then g3_fault_sum.py
import json,glob,os,re,subprocess,sys
from pyulog import ULog
import numpy as np
R='/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p17_refly/'
W=R+'g3_score/'
out={}
for rj in sorted(glob.glob(R+'g3/run_*_*.json')):
    i=int(re.search(r'run_(\d+)_',rj).group(1)); j=json.load(open(rj)); p=rj[:-5]+'.ulg'; tmp=None
    if not os.path.exists(p):
        tmp=W+'scan_tmp.ulg'; subprocess.run(['zstd','-qdf',p+'.zst','-o',tmp],check=True); p=tmp
    u=ULog(p,message_name_filter_list=['esc_status','indi_control_status','vehicle_status','vehicle_command_ack','logger_status'])
    par=dict(u.initial_parameters)
    ch={k:v for _,k,v in u.changed_parameters if k.startswith('SIM_GZ_ERPM')}
    d={k:[par.get(k),ch.get(k)] for k in set(ch)|{x for x in par if x.startswith('SIM_GZ_ERPM')}}
    D={}
    for x in u.data_list:
        if x.multi_id==0: D[x.name]=x.data
    e=D['esc_status']
    inc=[int(np.sum(np.clip(np.diff(e[f'esc[{m}].esc_errorcount'].astype(np.int64)),0,None))) for m in range(4)]
    s=D.get('indi_control_status')
    r=dict(params=d,types=sorted({int(v) for v in e['esc_connectiontype']}),errinc=inc,erpm_loss=j.get('erpm_loss'),erpm_frozen=j.get('erpm_frozen'),
           exit=j.get('exit_status'),error=j.get('error'),early=bool((j.get('g3_timeline') or {}).get('early_exit')),dropouts=len(u.dropouts))
    v=D['vehicle_status']; ns=v['nav_state'].astype(int); t=v['timestamp']
    seq=[int(ns[0])]; ex=None
    for a,b,tt in zip(ns,ns[1:],t[1:]):
        if a!=b:
            seq.append(int(b))
            if a==23 and ex is None: ex=[int(tt),int(b)]
    r['navseq']=seq; r['left']=ex
    if s is not None:
        act=s['mode_active'].astype(bool)
        for k in ('motor_rpm_stale_mask','motor_rpm_frozen_mask'):
            nz=(s[k]!=0)
            r[k]=int(np.bitwise_or.reduce(s[k].astype(int))) if len(s[k]) else 0
            r[k+'_t']=int(s['timestamp'][nz][0]) if nz.any() else None
            r[k+'_nact']=int((nz&act).sum())
        for k in ('allocator_valid','measurement_in_use','fault'):
            r[k+'_n']=int(((s[k]!=0) if k=='fault' else (s[k]==0))[act].sum())
        r['nact']=int(act.sum())
    out[i]=r
    if tmp: os.remove(tmp)
    pass
json.dump(out,open(W+'fault_scan.json','w'))
print('done',len(out))
