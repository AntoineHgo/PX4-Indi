"""Step metrics for the stock OFFBOARD 5 m step. usage: ana_pid.py ulg [t_step_nav14_offset]"""
import sys, numpy as np
from pyulog import ULog
u=ULog(sys.argv[1]); g=lambda n:u.get_dataset(n).data
vs=g('vehicle_status'); t=vs['timestamp']/1e6
nav=vs['nav_state']; e=[(t[i],nav[i]) for i in range(len(t)) if i==0 or nav[i]!=nav[i-1]]; print('nav edges',e)
t14=[a for a,b in e if b==14][0]
ts=g('trajectory_setpoint'); tt=ts['timestamp']/1e6
px=ts['position[0]']; base=np.nanmedian(px[(tt>t14+1)&(tt<t14+5)])
k=np.where((tt>t14)&(px>base+4))[0][0]; T0=tt[k]; print('step first sp t',T0,'base',base,'target',px[k])
gt=g('vehicle_local_position_groundtruth'); tg=gt['timestamp']/1e6
x=gt['x']; vx=np.hypot(gt['vx'],gt['vy']); x0=np.median(x[(tg>T0-3)&(tg<T0)])
w=(tg>=T0)&(tg<T0+15); tgt=x0+5.0
print('x0',x0,'peak speed m/s',vx[w].max().round(2),'overshoot m',(x[w].max()-tgt).round(3),'t to 5m',tg[w][np.argmax(x[w]>=x0+4.99)]-T0)
last=(tg>=T0+10)&(tg<T0+20);print('last 10s dist to target min/max',np.abs(x[last]-tgt).min().round(3),np.abs(x[last]-tgt).max().round(3))
q=g('vehicle_attitude'); tq=q['timestamp']/1e6; w_,x_,y_,z_=[q[f'q[{i}]'] for i in range(4)]
tilt=np.degrees(np.arccos(np.clip(1-2*(x_*x_+y_*y_),-1,1)))
for a,b in[(-5,0),(0,3),(3,10),(10,25)]:
    m=(tq>=T0+a)&(tq<T0+b);print('tilt window',a,b,'max',tilt[m].max().round(2))
