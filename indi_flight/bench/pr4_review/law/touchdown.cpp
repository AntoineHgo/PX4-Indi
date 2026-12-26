#include "sim.hpp"
// Touchdown on a ground plane with a port of the stock land detector (MulticopterLandDetector, direct actuator mode:
// no climb rate control flag, hover thrust estimate valid, no distance sensor, LNDMC_* and MPC_MANTHR_MIN defaults).
// The same program runs against a tree with and without TouchdownState.hpp.
struct Hys { double rise=.333, since=-1; bool state=false; bool update(double t,bool raw){ if(!raw){ since=-1; state=false; } else { if(since<0) since=t; if(t-since>=rise) state=true; } return state; } };
struct LD { float hte, thrmin; Hys gc, ml, ld;
  void update(double t,const Sim&s){ float thr=-s.out.thrust_setpoint(2); float vz=fabsf(s.v(2)); float vzmax=.25f*(ld.state?2.5f:1.f);
    bool low=thr<=thrmin+(hte-thrmin)*.6f; bool vert=!(vz<vzmax); bool hor=Vector2f(s.v(0),s.v(1)).norm()>1.5f;
    bool rot=Vector2f(s.w(0),s.w(1)).norm()>math::radians(20.f)*(ld.state?2.5f:1.f);
    bool gcraw=low&&!hor&&!vert; gc.update(t,gcraw); bool mlraw=thr<=.09f&&!rot&&gc.state; ml.update(t,mlraw); ld.update(t,ml.state); } };
static bool touchdownActive(const Sim&s){
#ifdef NEW_TOUCHDOWN_API
  return s.cyc.touchdown();
#else
  return false;
#endif
}
struct Log { double t_contact=-1,t_gc=-1,t_td=-1,t_ml=-1,t_ld=-1; float bounce=0,max_tilt=0,max_thr_after=0; };
// n_det: run the detector at 50 Hz and feed the flags to the mode
static void stepWithDetector(Sim&s,LD&d,bool force_gc=false){ int per=(int)(s.c.fs/50); if(s.k%per==0){ d.update(s.t,s); s.ground_contact=d.gc.state||force_gc; s.maybe_landed=d.ml.state; s.landed=d.ld.state; } s.step(); }
static Sim *make(Cfg&c,float thrmin,float trim,float ground){ Sim*s=new Sim(c); s->pc.thrust_min=thrmin; s->configure(); s->enter(); s->dist_ang=Vector3f(trim*c.G1(0),0,0); s->ground_z=ground; s->traj.timestamp_us=1; s->traj.yaw_rad=0; return s; }
static void setVel(Sim&s,float vz){ s.traj.position_m=Vector3f(NAN,NAN,NAN); s.traj.velocity_m_s=Vector3f(0,0,vz); s.traj.acceleration_m_s2=Vector3f(NAN,NAN,NAN); }
static void ride(const char*name,Cfg c,float thrmin,float trim,float climb_after_s,float climb_vz){
  float ground=3.f; Sim*sp=make(c,thrmin,trim,ground); Sim&s=*sp; LD d{c.hover,thrmin}; Log L; setVel(s,.7f); bool climbing=false; double t_climb=-1,t_lift=-1; float tilt_climb=0,tilt_before=0; float min_z=ground;
  for(int i=0;i<(int)(c.fs*14);i++){ stepWithDetector(s,d); bool td=touchdownActive(s);
    if(L.t_contact<0&&s.on_ground) L.t_contact=s.t; if(L.t_gc<0&&d.gc.state) L.t_gc=s.t; if(L.t_td<0&&td) L.t_td=s.t; if(L.t_ml<0&&d.ml.state) L.t_ml=s.t; if(L.t_ld<0&&d.ld.state) L.t_ld=s.t;
    if(L.t_contact>0&&!climbing){ L.bounce=std::max(L.bounce,ground-s.p(2)); tilt_before=std::max(tilt_before,s.tilt()); }
    if(!climbing&&climb_after_s>0&&L.t_contact>0&&s.t>L.t_contact+climb_after_s){ climbing=true; t_climb=s.t; setVel(s,climb_vz); }
    if(climbing){ tilt_climb=std::max(tilt_climb,s.tilt()); if(t_lift<0&&s.p(2)<ground-.1f) t_lift=s.t-t_climb; }
    if(L.t_contact>0&&!climbing&&s.t>L.t_contact+1.5) L.max_thr_after=std::max(L.max_thr_after,-s.out.thrust_setpoint(2)); }
  auto rel=[&](double t){ return t<0?-1.0:t-L.t_contact; };
  printf("%s hover %.3f trim %.2f: contact at %.2f s; after contact: ground_contact %.2f, touchdown %.2f, maybe_landed %.2f, landed %.2f s (-1 = never); bounce %.3f m; max thrust 1.5 s after contact %.3f",
    name,c.hover,trim,L.t_contact,rel(L.t_gc),rel(L.t_td),rel(L.t_ml),rel(L.t_ld),L.bounce,L.max_thr_after);
  if(climb_after_s>0) printf("; climb %.1f m/s %.1f s after contact (landed %d): max tilt before %.2f deg, during %.2f deg, 0.1 m up after %.2f s",climb_vz,climb_after_s,(int)d.ld.state,tilt_before,tilt_climb,t_lift);
  printf("\n"); delete sp; }
// Ground contact flag forced for flag_s at 4 s while the descent setpoint (0.7 m/s) runs since desc_start: height and
// tilt lost and recovery (tilt below 1 deg and speed within 0.1 m/s of the setpoint)
static void falseContact(const char*name,Cfg c,float thrmin,float trim,float flag_s,float desc_start){
  Sim*sp=make(c,thrmin,trim,NAN); Sim&s=*sp; setVel(s,0.f); double t0=4.0; float z0=0,max_loss=0,max_tilt=0,max_vdown=0; double t_rec=-1; bool seen=false,td_seen=false,started=false; float vsp=0;
  for(int i=0;i<(int)(c.fs*14);i++){ if(!started&&s.t>=desc_start){ started=true; vsp=.7f; setVel(s,vsp); z0=s.p(2); } if(s.k%(int)(c.fs/50)==0){ s.ground_contact=s.t>=t0&&s.t<t0+flag_s; } s.step(); td_seen|=touchdownActive(s);
    float nominal=z0+(started?vsp*(float)(s.t-desc_start):0.f); if(s.t>=t0){ max_loss=std::max(max_loss,s.p(2)-nominal); max_tilt=std::max(max_tilt,s.tilt()); max_vdown=std::max(max_vdown,s.v(2)); }
    if(s.t>=t0+flag_s){ bool ok=s.tilt()<1.f&&fabsf(s.v(2)-vsp)<.1f; if(ok&&!seen){ seen=true; t_rec=s.t-(t0+flag_s);} if(!ok){ seen=false; t_rec=-1; } } }
  printf("%s hover %.3f trim %.3f, descent setpoint since %.1f s, ground_contact forced %.1f s at 4 s: touchdown entered %d, max drop below the nominal %.2f m, max downward speed %.2f m/s, max tilt %.1f deg, recovered %.2f s after the flag cleared (-1 never), final tilt %.2f deg\n",
    name,c.hover,trim,desc_start,flag_s,(int)td_seen,max_loss,max_vdown,max_tilt,t_rec,s.tilt()); delete sp; }
int main(){ Cfg x; x.hover=.5f; Cfg q; q.G1=Vector3f(1757,1640,205); q.G2=2.7f; q.hover=.137f; q.tau_a=.033f;
  puts("-- descent to the ground (setpoint 0.7 m/s down), then optional climb");
  ride("x500",x,.12f,0.f,0,0); ride("x500",x,.12f,.01f,0,0); ride("light",q,.12f,.01f,0,0);
  puts("-- climb setpoint 1 m/s while touchdown (0.8 s after contact) and after landed (3 s after contact)");
  ride("x500",x,.12f,0.f,.8f,-1.f); ride("x500",x,.12f,.01f,.8f,-1.f); ride("x500",x,.12f,.01f,3.f,-1.f); ride("light",q,.12f,.01f,.8f,-1.f);
  puts("-- false ground_contact in flight");
  falseContact("x500",x,.12f,.01f,.5f,1.f); falseContact("x500",x,.12f,.01f,.5f,99.f); falseContact("x500",x,.12f,.01f,.5f,3.8f);
  falseContact("light",q,.12f,.002f,.5f,1.f); falseContact("light",q,.12f,.002f,.5f,99.f); falseContact("light",q,.12f,.01f,.5f,1.f); }
