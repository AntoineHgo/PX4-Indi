#include "sim.hpp"
// Touchdown in two stages, with the port of the stock land detector of touchdown.cpp (direct actuator mode: maybe_landed
// needs a thrust setpoint of at most MPC_MANTHR_MIN + 0.01 = 0.09). cmd hover: hover thrust in command units.
struct Hys { double since=-1; bool state=false; void update(double t,bool raw){ if(!raw){ since=-1; state=false; } else { if(since<0) since=t; if(t-since>=.333) state=true; } } };
struct LD { float hte; Hys gc, ml, ld;
  void update(double t,const Sim&s){ float thr=-s.out.thrust_setpoint(2); float vz=fabsf(s.v(2));
    bool gcraw=thr<=.12f+(hte-.12f)*.6f && Vector2f(s.v(0),s.v(1)).norm()<=1.5f && vz<.25f*(ld.state?2.5f:1.f); gc.update(t,gcraw);
    ml.update(t,thr<=.09f && Vector2f(s.w(0),s.w(1)).norm()<=math::radians(20.f)*(ld.state?2.5f:1.f) && gc.state); ld.update(t,ml.state); } };
static Cfg light(float cmd_hover,float gain){ Cfg q; q.G1=Vector3f(1757,1640,205); q.G2=2.7f; q.tau_a=.033f; q.hover=cmd_hover*gain; q.gain=gain; return q; }
static Sim *make(Cfg c,float trim,float ground){ Sim*s=new Sim(c); s->pc.thrust_min=.12f; s->configure(); s->enter(); s->dist_ang=Vector3f(trim*c.G1(0),0,0); s->ground_z=ground; s->traj.timestamp_us=1; s->traj.yaw_rad=0; return s; }
static void setVel(Sim&s,float vz){ s.traj.position_m=Vector3f(NAN,NAN,NAN); s.traj.velocity_m_s=Vector3f(0,0,vz); s.traj.acceleration_m_s2=Vector3f(NAN,NAN,NAN); }
static void detect(Sim&s,LD&d){ if(s.k%(int)(s.c.fs/50)==0){ d.update(s.t,s); s.ground_contact=d.gc.state; s.maybe_landed=d.ml.state; s.landed=d.ld.state; } }
static int fails=0;
static const char* verdict(bool ok){ if(!ok) fails++; return ok?"PASS":"FAIL"; }
static void ride(float h,float g){ Sim&s=*make(light(h,g),0.f,3.f); LD d{h}; setVel(s,.7f); double tc=-1,tg=-1,tm=-1,tl=-1; float thr_gc=1.f;
  for(int i=0;i<(int)(s.c.fs*14);i++){ detect(s,d); s.step(); if(tc<0&&s.on_ground) tc=s.t; if(tc<0) continue;
    if(tg<0&&d.gc.state) tg=s.t; if(tm<0&&d.ml.state) tm=s.t; if(tl<0&&d.ld.state) tl=s.t; if(tm<0) thr_gc=std::min(thr_gc,-s.out.thrust_setpoint(2)); }
  auto r=[&](double t){ return t<0?-1.0:t-tc; };
  printf("%s land cmd hover %.3f gain %.1f: ground_contact %.2f, maybe_landed %.2f, landed %.2f s after contact (-1 never), lowest thrust before maybe_landed %.3f\n",verdict(tg>=0&&tm>=0&&tl>=0),h,g,r(tg),r(tm),r(tl),thr_gc); delete &s; }
// contact stage held at MPC_THR_MIN: is maybe_landed still reached? (information, no verdict)
static void atThrMin(){ Sim&s=*make(light(.137f,1.f),0.f,3.f); s.contact_thrust=.12f; LD d{.137f}; setVel(s,.7f); bool gc=false,ml=false; float thr=1.f;
  for(int i=0;i<(int)(s.c.fs*14);i++){ detect(s,d); s.step(); gc|=d.gc.state; ml|=d.ml.state; if(d.gc.state) thr=std::min(thr,-s.out.thrust_setpoint(2)); }
  printf("info contact stage at MPC_THR_MIN .12: ground_contact %d, maybe_landed %d, lowest thrust after ground_contact %.3f (limit .09)\n",(int)gc,(int)ml,thr); delete &s; }
// airframes with MPC_MANTHR_MIN 0 get a contact minimum of 0 (information, no verdict)
static void zeroMin(float flag_s){ Sim&s=*make(light(.137f,1.f),.03f,NAN); s.contact_thrust=0.f; setVel(s,.7f); float max_tilt=0;
  for(int i=0;i<(int)(s.c.fs*8);i++){ s.ground_contact=s.t>=4.&&s.t<4.+flag_s; s.step(); if(s.t>=4.) max_tilt=std::max(max_tilt,s.tilt()); }
  printf("info contact minimum 0, false contact %.1f s, trim .03: max tilt %.1f deg\n",flag_s,max_tilt); delete &s; }
// ground_contact forced at 4 s, descent at 0.7 m/s (or hover)
static void falseContact(float flag_s,float vz,float limit_deg){ Sim&s=*make(light(.137f,1.f),.03f,NAN); setVel(s,0.f); float max_tilt=0,z0=0,drop=0; bool td=false; float min_thr=1.f;
  for(int i=0;i<(int)(s.c.fs*10);i++){ if(i==(int)(s.c.fs*1)) setVel(s,vz); s.ground_contact=s.t>=4.&&s.t<4.+flag_s; if(i==(int)(s.c.fs*4)) z0=s.p(2); s.step();
    if(s.t>=4.){ max_tilt=std::max(max_tilt,s.tilt()); td|=s.cyc.touchdown(); drop=std::max(drop,s.p(2)-z0-vz*(float)(s.t-4.)); min_thr=std::min(min_thr,-s.out.thrust_setpoint(2)); } }
  bool ok= vz>0 ? max_tilt<limit_deg : (!td&&max_tilt<limit_deg&&drop<.05f);
  printf("%s false contact %.1f s, descent %.1f m/s, trim .03: touchdown %d, max tilt %.1f deg, drop beyond setpoint %.2f m, lowest thrust %.3f\n",verdict(ok),flag_s,vz,(int)td,max_tilt,drop,min_thr); delete &s; }
// position topic stalls while yawing: rate and yaw rate feedforward must go, the heading returns to the last q_d
static void stallFf(){ Sim&s=*make(light(.2f,1.f),0.f,NAN); s.traj.position_m=Vector3f(0,0,0); s.traj.yaw_rad=NAN; s.traj.yawspeed_rad_s=1.f;
  for(int i=0;i<(int)(s.c.fs*4);i++) s.step(); s.pos_run=false; Quatf qd=s.pout.q_d; float ff=s.pout.yawspeed_rad_s;
  for(int i=0;i<(int)(s.c.fs*.9f);i++) s.step(); float err=math::degrees(fabsf(wrap_pi(Eulerf(s.q).psi()-Eulerf(qd).psi())));
  printf("%s stalled position topic, last yaw rate ff %.2f rad/s: heading %.1f deg from the last q_d 0.9 s later\n",verdict(err<5.f),ff,err); delete &s; }
// position topic stalls during a touchdown, then the land detector flags are lost
static void stallTouchdown(){ Sim&s=*make(light(.2f,1.f),0.f,3.f); setVel(s,.7f); LD d{.2f};
  for(int i=0;i<(int)(s.c.fs*12)&&!s.cyc.touchdown();i++){ detect(s,d); s.step(); }
  bool entered=s.cyc.touchdown(); for(int i=0;i<(int)(s.c.fs*.2f);i++) s.step(); float thr_td=-s.out.thrust_setpoint(2);
  s.pos_run=false; s.ground_contact=s.maybe_landed=s.landed=false; for(int i=0;i<(int)(s.c.fs*.1f);i++) s.step();
  printf("%s stalled position topic in a touchdown, flags lost: touchdown %d -> %d, thrust %.3f -> %.3f (position loop %.3f)\n",verdict(entered&&!s.cyc.touchdown()),(int)entered,(int)s.cyc.touchdown(),thr_td,-s.out.thrust_setpoint(2),s.pout.thrust); delete &s; }
int main(){ for(float h: {.137f,.16f,.2f,.5f}) for(float g: {.8f,.9f,1.f}) ride(h,g);
  for(float f: {.1f,.2f,.3f,.4f,.5f}) falseContact(f,.7f,15.f); falseContact(.5f,0.f,3.f); stallFf(); stallTouchdown(); atThrMin(); for(float f: {.1f,.2f,.3f,.5f}) zeroMin(f);
  printf("%d failed\n",fails); return fails!=0; }
