import sys, json, numpy as np
sys.path.insert(0,'/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench')
import metrics
from pyulog import ULog
for r in sys.argv[1:]:
    u=ULog(r+'/flight.ulg'); run=json.load(open(r+'/run.json'))
    ev={e['name']:e for e in run['events']}; t0=ev['sat']['t_us']*1e-6; t1=t0+6
    D={x.name:x.data for x in u.data_list}
    vs=D['vehicle_status']; tv=vs['timestamp']*1e-6; nav=vs['nav_state']
    w=(tv>=t0-4)&(tv<=t1+10); print(r,'nav_state in [sat-4,sat+16]:',sorted(set(nav[w].tolist())), 'nav at t0-5..', sorted(set(nav[(tv>=t0-8)&(tv<=t0)].tolist())))
    am=D['actuator_motors']; tm=am['timestamp']*1e-6; M=np.column_stack([am['control[%d]'%i] for i in range(4)])
    m=(tm>=t0)&(tm<=t1); print(' max motor (any) in window %.3f; max of min-over-motors %.3f; s any>=0.95: %.2f'%(M[m].max(), M[m].min(axis=1).max(), (M[m].max(axis=1)>=0.95).sum()/800))
    mh=(tm>=ev['hov']['t_us']*1e-6)&(tm<t0); print(' mean motor in scaled hover pre-step %.3f'%M[mh].mean())
    gt,_=metrics.truth_local_position(u); tp=gt['timestamp']*1e-6; P=np.column_stack([gt['x'],gt['y'],gt['z']])
    h=np.array(run['hold_pos_ned']); span=(tp>=t1)&(tp<=t1+5)
    dev=np.linalg.norm(P[span]-h,axis=1); ok=dev<=0.3; bad=np.where(~ok)[0]
    print(' hover truth z pre-scale %.2f, z at sat start %.2f, z min height in sat window %.2f'%(-np.median(P[(tp>=ev['hov']['t_us']*1e-6-1)&(tp<ev['hov']['t_us']*1e-6),2]), -np.median(P[(tp>=t0-.2)&(tp<t0),2]), -P[(tp>=t0)&(tp<=t1),2].max()))
    print(' recovery within span (t1..t1+5): dev max %.2f, ok at end %s, from %s s'%(dev.max(), ok[-1], None if ok[-1]==False else (0 if len(bad)==0 else float(tp[span][bad[-1]+1]-t1))))
    wl=(tp>=t0)&(tp<=t1+5); print(' min height in sat..+5: %.2f'%(-P[wl,2].max()))
