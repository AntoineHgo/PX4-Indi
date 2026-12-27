#include "sim.hpp"
// Position loss after a touchdown (final_review.md R1). Land detector flags are scripted, not detected.
// "stop": no position cycle any more. "nan": cycles run with no position/velocity (PositionControl rejects them).
#include <cstring>
static uint64_t g_hash=1469598103934665603ull;
static void mix(float f){ uint32_t x; memcpy(&x,&f,4); g_hash=(g_hash^x)*1099511628211ull; }
static float thr(const Sim&s){ return -s.out.thrust_setpoint(2); }
static void run(Sim&s,double sec){ for(int i=0;i<(int)(s.c.fs*sec);i++){ s.step(); mix(thr(s)); for(int m=0;m<4;m++) mix(s.u_cmd(m)); } }
static Sim *make(const Cfg&c,float ground){ Sim*s=new Sim(c); s->pc.thrust_min=.12f; s->configure(); s->enter(); s->ground_z=ground; s->traj.timestamp_us=1; s->traj.yaw_rad=0;
  s->traj.position_m=Vector3f(NAN,NAN,NAN); s->traj.velocity_m_s=Vector3f(0,0,.7f); s->traj.acceleration_m_s2=Vector3f(NAN,NAN,NAN); return s; }
static void lose(Sim&s,bool nan){ if(nan){ s.pos_valid=false; } else { s.pos_run=false; } }
// flags in the order of the land detector: 1 ground_contact, 2 + maybe_landed, 3 + landed
static void flags(Sim&s,int n){ s.ground_contact=n>=1; s.maybe_landed=n>=2; s.landed=n>=3; }
static void touch(Sim&s,int stage){ for(int n=1;n<=stage;n++){ flags(s,n); run(s,.7); } }
static int fails=0;
static const char*verdict(bool ok){ if(!ok) fails++; return ok?"PASS":"FAIL"; }

static void caseA(const char*name,const Cfg&c,bool nan){ Sim*sp=make(c,.5f); Sim&s=*sp; run(s,2.0); bool on=s.on_ground; touch(s,3); run(s,1.0);
  float before=thr(s), z0=s.p(2); lose(s,nan); float mx=0, up=0; double t_up=-1, t0=s.t;
  for(int i=0;i<(int)(c.fs*5);i++){ run(s,1.0/c.fs); mx=std::max(mx,thr(s)); up=std::max(up,z0-s.p(2)); if(t_up<0&&thr(s)>.02f) t_up=s.t-t0; }
  printf("A %s %-4s: on ground %d, thrust before loss %.3f, max in 5 s after %.3f (first > 0.02 at %.2f s), lifted %.3f m  %s\n",name,nan?"nan":"stop",(int)on,before,mx,t_up,up,verdict(on&&before<.01f&&mx<.01f)); delete sp; }

// false contact in flight: stage 3 = landed true, then position lost for 2 s, then all flags clear
static void caseB(const char*name,const Cfg&c,bool nan){ Sim*sp=make(c,NAN); Sim&s=*sp; run(s,2.0); touch(s,3); float before=thr(s); lose(s,nan); float mx=0;
  for(int i=0;i<(int)(c.fs*2);i++){ run(s,1.0/c.fs); mx=std::max(mx,thr(s)); }
  float held=thr(s); flags(s,0); double t0=s.t,t_first=-1,t_full=-1;
  for(int i=0;i<(int)(c.fs*3);i++){ run(s,1.0/c.fs); if(t_first<0&&thr(s)>.5f*c.hover) t_first=s.t-t0; if(t_full<0&&thr(s)>.95f*c.hover) t_full=s.t-t0; }
  printf("B %s %-4s landed : thrust %.3f before loss, %.3f after 2 s lost (max %.3f); after flags clear: > 0.5 hover %.4f s, > 0.95 hover %.4f s  %s\n",name,nan?"nan":"stop",before,held,mx,t_first,t_full,verdict(t_full>=0&&t_full<.1)); delete sp; }

// ground_contact (stage 1) or maybe_landed (stage 2), landed false, flags stay set while the position is lost
static void caseB2(const char*name,const Cfg&c,bool nan,int stage){ Sim*sp=make(c,NAN); Sim&s=*sp; run(s,2.0); touch(s,stage); float before=thr(s); lose(s,nan); double t0=s.t,t_full=-1;
  for(int i=0;i<(int)(c.fs*3);i++){ run(s,1.0/c.fs); if(t_full<0&&thr(s)>.95f*c.hover) t_full=s.t-t0; }
  printf("B %s %-4s stage %d: thrust %.3f before loss, > 0.95 hover %.3f s after the loss began, final %.3f  %s\n",name,nan?"nan":"stop",stage,before,t_full,thr(s),verdict(t_full>=0&&t_full<1.1)); delete sp; }

static void caseC(const char*name,const Cfg&c){ g_hash=1469598103934665603ull; Sim*sp=make(c,.5f); Sim&s=*sp; run(s,2.0); touch(s,3); run(s,2.0);
  float end=thr(s); printf("C %s      : normal touchdown, final thrust %.3f, hash of thrust and motor commands %016llx  %s\n",name,end,(unsigned long long)g_hash,verdict(end<.01f)); delete sp; }

int main(){ Cfg x; x.hover=.5f; Cfg q; q.G1=Vector3f(1757,1640,205); q.G2=2.7f; q.hover=.137f; q.tau_a=.033f;
  const Cfg*cfg[2]={&x,&q}; const char*nm[2]={"x500 ","light"};
  for(int k=0;k<2;k++){ for(int n=0;n<2;n++){ caseA(nm[k],*cfg[k],n); caseB(nm[k],*cfg[k],n); caseB2(nm[k],*cfg[k],n,1); caseB2(nm[k],*cfg[k],n,2); } caseC(nm[k],*cfg[k]); }
  printf("%d FAIL\n",fails); return fails?1:0; }
