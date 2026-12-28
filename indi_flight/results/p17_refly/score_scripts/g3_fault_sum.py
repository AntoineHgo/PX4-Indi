# Why: summary of g3_fault_scan.py output. Run from the repo root.
import json
d={int(k):v for k,v in json.load(open('build/p17_refly/g3_score/fault_scan.json')).items()}
def drp(r): return any(k.endswith('DRP') and any(x for x in v if x) for k,v in r['params'].items())
L=[i for i in d if d[i]['erpm_loss']]; F=[i for i in d if d[i]['erpm_frozen']]
P=[i for i in d if drp(d[i])]; E_=[i for i in d if sum(d[i]['errinc'])>0]
print('types',{tuple(r['types']) for r in d.values()},'dropouts>0',[i for i in d if d[i]['dropouts']])
print('loss',len(L),'frozen',len(F),F,'drp',len(P),'errinc>0',len(E_),'errinc nonloss',len(set(E_)-set(L)))
print('drp & not loss',len(set(P)-set(L)),'drp without errinc',sorted(set(P)-set(E_)))
for i in L+F:
    r=d[i]; l=r['erpm_loss'] or r['erpm_frozen']
    lt=r['left']; 
    print(i,'L' if i in L else 'F',l['motor'],r['errinc'],r.get('motor_rpm_stale_mask'),r.get('motor_rpm_frozen_mask'),r.get('motor_rpm_stale_mask_nact'),r['navseq'],
     'exit_after_on=%.2f'%((lt[0]-l['on_us'])/1e6) if lt and l.get('on_us') else lt, 'stale_after_on=%.3f'%((r['motor_rpm_stale_mask_t']-l['on_us'])/1e6) if r.get('motor_rpm_stale_mask_t') and l.get('on_us') else '', r['early'])
O=[i for i in d if i not in L+F]
print('non-loss with stale',[i for i in O if d[i].get('motor_rpm_stale_mask')],'frozen',[i for i in O if d[i].get('motor_rpm_frozen_mask')])
print('non-loss left mode early',[i for i in O if d[i]['early']],'no status',[i for i in d if 'nact' not in d[i]],'never 23',[i for i in d if 23 not in d[i]['navseq']])
print('alloc invalid',[(i,d[i]['allocator_valid_n']) for i in d if d[i].get('allocator_valid_n')])
print('meas not in use',[(i,d[i]['measurement_in_use_n'],d[i]['nact']) for i in d if d[i].get('measurement_in_use_n')][:20])
pass
