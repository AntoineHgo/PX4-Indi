#include "sim.hpp"
// port of MulticopterLandDetector::_get_ground_contact_state() with flag_control_climb_rate_enabled = false (SetpointType::DirectActuators), valid hover thrust estimate, no distance sensor
struct LD { float hte, thrmin; double since=-1; bool state=false; float vzmax=.25f; bool update(double t,const Sim&s){ float thr=-s.out.thrust_setpoint(2); bool raw= thr<=thrmin+(hte-thrmin)*.6f && fabsf(s.v(2))<vzmax && Vector2f(s.v(0),s.v(1)).norm()<1.5f; if(!raw){since=-1;state=false;} else { if(since<0) since=t; if(t-since>.333) state=true;} return state; } };
static void bob(const char*n,Cfg c,float thrmin,float amp,float w,float K,float trim,bool cut){ Sim s(c); s.pc.thrust_min=thrmin; s.rc.rate_bandwidth_rad_s=Vector3f(K,K,K); s.rc.actuator_time_constant_s=c.tau_a; s.configure(); s.enter(); LD ld{c.hover,thrmin}; s.dist_ang=Vector3f(trim*c.G1(0),0,0); s.traj.timestamp_us=1; s.traj.yaw_rad=0; float gc=0,mt=0,mw=0; int td=0; double first=-1; int edges=0; bool prev=false; 
  for(int i=0;i<c.fs*25;i++){ float T=s.t; s.traj.position_m=Vector3f(0,0,-amp*(1-cosf(w*T))); s.traj.velocity_m_s=Vector3f(0,0,-amp*w*sinf(w*T)); s.traj.acceleration_m_s2=Vector3f(0,0,-amp*w*w*cosf(w*T)); s.step();
#ifdef NEW_TOUCHDOWN_API
 td|=s.cyc.touchdown();
#endif
 bool g=ld.update(s.t,s); s.ground_contact=cut&&g; if(g&&!prev){edges++; if(first<0) first=s.t;} prev=g; gc+=g/c.fs; if(s.t>4){ mt=std::max(mt,s.tilt()); mw=std::max(mw,s.w.norm()); } }
  printf("%s hover %.3f thr_min %.2f (low-throttle limit %.2f x hover), z sine amp %.1f m peak acc %.2f m/s2, trim torque %.2f, cut %d: ground_contact %d times, total %.2f s, max tilt %.1f deg, max rate %.2f rad/s, touchdown state %d\n",n,c.hover,thrmin,(thrmin+(c.hover-thrmin)*.6f)/c.hover,amp,amp*w*w,trim,cut,edges,gc,mt,mw,td); }
// payload drop of a mass fraction: thrust per command up, estimate of the hover thrust not yet converged
static void payload(Cfg c,float thrmin,float frac,float trim,float hte_tau){ Sim s(c); s.pc.thrust_min=thrmin; s.configure(); s.enter(); LD ld{c.hover,thrmin}; s.dist_ang=Vector3f(trim*c.G1(0),0,0); for(int i=0;i<c.fs*3;i++) s.step(); s.c.hover=c.hover*(1-frac); double t0=s.t; double tg=-1; float mt=0,mw=0; for(int i=0;i<c.fs*3;i++){ s.step(); ld.hte+=(s.c.hover-ld.hte)*(1/c.fs)/hte_tau; bool g=ld.update(s.t,s); s.ground_contact=g; if(g&&tg<0) tg=s.t-t0; if(tg>0&&s.t<t0+tg+.6){ mt=std::max(mt,s.tilt()); mw=std::max(mw,s.w.norm()); } }
  printf("payload drop %.0f %%, estimate converges with tau %.1f s, trim %.2f: ground_contact %.2f s after the drop, within the next 0.6 s max tilt %.1f deg, rate %.2f rad/s\n",frac*100,hte_tau,trim,tg,mt,mw); }
int main(){ Cfg q; q.G1=Vector3f(1757,1640,205); q.G2=2.7f; q.hover=.137f; q.tau_a=.033f; 
 bob("light quad",q,.12f,1.f,1.1f,8.5f,0.01f,true); bob("light quad",q,.12f,1.f,1.1f,8.5f,0.01f,false); bob("light quad",q,.12f,.3f,1.1f,8.5f,0.01f,true); bob("light quad",q,.05f,1.f,1.1f,8.5f,0.01f,true); q.hover=.18f; bob("light quad",q,.12f,1.f,1.1f,8.5f,.01f,true); 
 Cfg x; x.hover=.592f; bob("x500",x,.12f,1.f,1.1f,10,0.03f,true); x.hover=.5f; for(float tr:{0.f,.03f,.06f}) payload(x,.12f,.4f,tr,3.f); payload(x,.12f,.4f,.03f,1.f); }
