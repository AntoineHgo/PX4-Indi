# Why: draws 75/76/143 refusal facts from the ulg (ack 176, nav_state, rates, tilt). 148 is a comparison draw.
# Run: PYTHONPATH=/tmp/p12_pydeps /usr/bin/python3 indi_flight/results/p17_refly/score_scripts/g3_rc1.py
import numpy as np
from pyulog import ULog
for n in ('075_lhs','076_lhs','143_corner_C5','148_corner_C6'):
    u=ULog(f'/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p17_refly/g3/run_{n}.ulg'); t0=u.start_timestamp
    D={d.name:d.data for d in u.data_list if d.multi_id==0}
    s=lambda t:(t-t0)*1e-6
    a=D['vehicle_command_ack']; acks=[(int(r),round(float(s(t)),2)) for c,r,t in zip(a['command'],a['result'],a['timestamp']) if c==176]
    v=D['vehicle_status']; ns=v['nav_state']; seq=[(int(ns[0]),round(float(s(v['timestamp'][0])),2))]+[(int(b),round(float(s(t)),2)) for a_,b,t in zip(ns,ns[1:],v['timestamp'][1:]) if a_!=b]
    r=D['vehicle_angular_velocity']; rt=s(r['timestamp']); w=np.array([r[f'xyz[{i}]'] for i in range(3)])
    ref=acks[-1][1] if n<'148' else rt[-1]
    m=(rt>ref-2)&(rt<=ref)
    q=D['vehicle_attitude']; qw,x,y,z=[q[f'q[{i}]'] for i in range(4)]; tilt=np.degrees(np.arccos(np.clip(1-2*(x*x+y*y),-1,1)))
    ld=D['vehicle_land_detected']
    print(n,acks,seq,'peak',np.abs(w[:,m]).max(1).round(2),'tilt',round(float(tilt.max()),1),'nan',bool(np.isnan(w).any()),'landed_end',int(ld['landed'][-1]),'end',round(float(rt[-1]),1),'drop',len(u.dropouts))
