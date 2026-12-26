#include "sim.hpp"
static Vector3f nan3(){return Vector3f(NAN,NAN,NAN);} 
static void inc(float fs,float incmax){ Cfg c; c.fs=fs; Sim s(c); s.rc.max_increment=incmax/fs; s.configure(); s.enter(); s.w=Vector3f(4.f,0,0); float maxt=0; double tset=-1; bool bad=false; for(int i=0;i<(int)(fs*6);i++){ s.step(); maxt=std::max(maxt,s.tilt()); if(tset<0&&s.t>.1&&s.tilt()<5&&fabsf(s.w(0))<.5f) tset=s.t; }
  printf("fs %5.0f INC_MAX %4.0f bound %.4f: roll upset 4 rad/s -> max tilt %.1f deg, settled %.2f, final tilt %.1f, z %.1f\n",fs,incmax,incmax/fs,maxt,tset,s.tilt(),s.p(2)); }
static void entry(float v0, float tilt_max_deg, bool ff){ Cfg c; Sim s(c); s.pc.tilt_max_rad=math::radians(tilt_max_deg); s.pc.jerk_feedforward=ff; s.pc.velocity_xy_max_m_s=12; s.configure(); s.v=Vector3f(v0,0,0); s.enter(); float maxt=0, maxsp=0, over=0; for(int i=0;i<800*3;i++){ s.step(); maxt=std::max(maxt,s.tilt()); float sp=acosf(math::constrain(Dcmf(s.pout.q_d)(2,2),-1.f,1.f))*57.3f; maxsp=std::max(maxsp,sp); if(s.tilt()>tilt_max_deg+2) over+=1/800.f; }
  printf("entry at %.0f m/s, tilt limit %.0f, jerk ff %d: max attitude setpoint tilt %.1f, max tilt %.1f deg, time above limit+2deg %.2f s, z change %.2f m\n",v0,tilt_max_deg,ff,maxsp,maxt,over,s.p(2)); }
int main(){ inc(800,800); inc(800,80); inc(800,40); inc(800,8); inc(2000,800); inc(2000,80); 
 for(float v: {5.f,10.f,12.f}) for(int ff: {1,0}) entry(v,45,ff); entry(10,30,1); entry(10,30,0); }
