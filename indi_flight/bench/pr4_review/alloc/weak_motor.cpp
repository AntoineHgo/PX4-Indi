#include <initializer_list>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include "IndiControlCycle.hpp"
#include "MeasuredRotor.hpp"
bool g_nohold=false; bool g_fix=false;
using namespace matrix; using V=IndiAllocator::Vector4f;
struct Res{float gmin=9,gmax=0;float max_tilt_err,max_tilt,max_pos,zero_ms,min_z,rp_err_int; float zero_run;};
struct Scn{ float hover=.592f; Vector3f g1{176.5f,175.7f,12.43f}; float g2=.1565f; float tau=.02f; float yaw_step=0; float xstep=0; float zvel=0; float dist_roll=0, dist_t0=0, dist_T=0; float yawtrim=0; float T=4; bool print=false; float Kr=10,Ky=10; float gain_m0=1.f; float att=6.5f; int rr=0; float dt=.00125f; bool hold_ok=true; float acttc=0; float weak_t=99;};
Res run(const Scn&s){
  const float dt=s.dt; IndiControlCycle c;
  ActuatorEffectiveness::EffectivenessMatrix e; e.setZero(); float px[4]={.174f,-.174f,.174f,-.174f},py[4]={.174f,-.174f,-.174f,.174f},km[4]={.05f,.05f,-.05f,-.05f};
  for(int i=0;i<4;i++){e(0,i)=-6.5f*py[i];e(1,i)=6.5f*px[i];e(2,i)=6.5f*km[i];e(5,i)=-6.5f;}
  if(!c.allocator().setEffectiveness(e,4,4,0)) {printf("geom\n");exit(1);}
  c.allocator().setGainTimeConstant(.2f); c.allocator().setActuatorModel(s.acttc>0?s.acttc:s.tau,0);
  IndiRateLoop::Config rc; rc.attitude_p_gain=Vector3f(s.att,s.att,2.8f); rc.yaw_weight=.4f; rc.rate_bandwidth_rad_s=Vector3f(s.Kr,s.Kr,s.Ky); rc.g1=s.g1; rc.g2_yaw_rad_s=s.g2; rc.actuator_time_constant_s=s.acttc>0?s.acttc:s.tau; rc.actuator_blend_time_constant_s=1; rc.lead_scale=1; rc.measurement_delay_samples=0; rc.max_increment=800*dt; rc.gyro_cutoff_hz=40; rc.gyro_derivative_cutoff_hz=20;
  if(!c.setRateConfig(rc)){printf("rc\n");exit(1);}
  IndiPositionLoop::Config pc; pc.position_p_gain=Vector3f(1.2f,1.2f,1); pc.velocity_p_gain=Vector3f(2.4f,2.4f,4); pc.velocity_xy_integral_gain=.48f; pc.velocity_xy_max_m_s=12; pc.velocity_up_max_m_s=3; pc.velocity_down_max_m_s=1.5f; pc.tilt_max_rad=math::radians(45.f); pc.thrust_min=.12f*(s.hover>.12f/0.9f?1.f:.5f); pc.thrust_max=1; pc.thrust_xy_margin=.3f; pc.hover_thrust=s.hover; pc.measurement_delay_samples=1;
  if(!c.setPositionConfig(pc)){printf("pc\n");exit(1);}
  // plant
  V u; u.setAll(s.hover); Vector3f w,p,v; Quatf q; 
  math::LowPassFilter2p<Vector3f> lp(1/dt,40.f); AlphaFilter<Vector3f> al; al.setCutoffFreq(1/dt,20.f); Vector3f wprev;
  IndiControlCycle::EntryState es; es.now_us=1000000; es.q=q; es.u_meas=u; es.specific_force_body_m_s2=Vector3f(0,0,-9.81f); es.dt_s=dt; c.enter(es);
  Res r{}; uint64_t t0=1000000; float zr=0; Vector3f sf(0,0,-9.81f); auto B=c.allocator().effectiveness(); V cprev=B*u;
  Vector3f wf; V cap=u,pub=u; float yawsp=0; float wpk=0; bool first=true;
  for(int k=1;k*dt<s.T;k++){ float t=k*dt; uint64_t now=t0+(uint64_t)(t*1e6f);
    c.sampleSpecificForce(sf,dt);
    if(k%(int)lroundf(.01f/dt)==0){ IndiControlCycle::PositionInput pi; pi.now_us=now; pi.position_m=p; pi.velocity_m_s=v; pi.q=q; pi.specific_force_body_m_s2=sf; pi.dt_s=.01f;
      pi.trajectory.timestamp_us=now; bool on=t>1.f; yawsp=on?s.yaw_step:0; pi.trajectory.position_m=Vector3f(NAN,NAN,NAN); 
      pi.trajectory.position_m=Vector3f(0,0,0); pi.trajectory.velocity_m_s=Vector3f(NAN,NAN,NAN); pi.trajectory.acceleration_m_s2=Vector3f(NAN,NAN,NAN);
      if(on&&s.xstep!=0){pi.trajectory.position_m(1)=s.xstep;} if(on&&s.zvel!=0){pi.trajectory.position_m(2)=NAN;pi.trajectory.velocity_m_s(2)=s.zvel;} 
      pi.trajectory.yaw_rad=yawsp; c.updatePosition(pi);}
    Vector3f wl=lp.apply(w); Vector3f raw=(wl-wprev)/dt; wprev=wl; if(first){raw.zero();first=false;} Vector3f wd=al.update(raw);
    IndiControlCycle::RateInput ri; ri.q=q; ri.omega_rad_s=wl; ri.omega_dot_rad_s2=wd; if(s.rr>0){ cap(k%s.rr % 4)=u(k%s.rr % 4); if(s.rr<4) cap=u; if(k%s.rr==s.rr-1) pub=cap; ri.u_meas=pub; } else ri.u_meas=u; for(bool&b:ri.rpm_usable)b=true; ri.dt_s=dt; ri.now_us=now;
    auto o=c.updateRate(ri);
    if(t>1){ if(o.allocation.scale_roll_pitch<.02f){r.zero_ms+=dt*1e3f; zr+=dt*1e3f; if(zr>r.zero_run)r.zero_run=zr;} else zr=0; }
    V cmd=o.allocation.u_cmd; for(int i=0;i<4;i++){ r.gmin=fminf(r.gmin,c.gain()(i)); r.gmax=fmaxf(r.gmax,c.gain()(i)); } for(int i=0;i<4;i++){float g=(i==0&&t>s.weak_t)?s.gain_m0:1.f; u(i)+=(cmd(i)*g-u(i))*(1-expf(-dt/s.tau));}
    V ct=B*u; Vector3f al3(s.g1(0)*ct(0),s.g1(1)*ct(1),s.g1(2)*ct(2)+s.g2*(ct(2)-cprev(2))/dt); cprev=ct;
    if(t>s.dist_t0&&t<s.dist_t0+s.dist_T) al3(0)+=s.dist_roll; if(t>.2f) al3(2)+=s.yawtrim;
    // rigid body, inertia ratios unknown: no gyroscopic coupling
    w+=al3*dt; q=(q*Quatf(AxisAnglef(w*dt))).normalized();
    sf=Vector3f(0,0,ct(3)*9.81f/s.hover); Vector3f a=q.rotateVector(sf)+Vector3f(0,0,9.81f); v+=a*dt; p+=v*dt;
    float tilt=acosf(math::constrain(Dcmf(q)(2,2),-1.f,1.f))*57.3f; if(t>1){r.max_tilt=fmaxf(r.max_tilt,tilt); r.max_pos=fmaxf(r.max_pos,Vector2f(p(0),p(1)-0).norm()); }
    if(s.print&&k%20==0) printf("%.3f roll %.1f pitch %.1f yaw %.1f | u %.2f %.2f %.2f %.2f | s_rp %.2f s_y %.2f T %.2f tau_r %.3f tau_y %.3f p %.2f %.2f %.2f\n",(double)t,(double)Eulerf(q).phi()*57.3,(double)Eulerf(q).theta()*57.3,(double)Eulerf(q).psi()*57.3,(double)cmd(0),(double)cmd(1),(double)cmd(2),(double)cmd(3),(double)o.allocation.scale_roll_pitch,(double)o.allocation.scale_yaw,-(double)ct(3),(double)ct(0),(double)ct(2),(double)p(0),(double)p(1),(double)p(2));
    if(t>1.6f&&t<s.T) r.rp_err_int=fmaxf(r.rp_err_int,fabsf(w(0)));
    if(!p.isAllFinite())break;
  } return r; }
void cmp(const char*n,Scn s){ for(int f=0;f<2;f++){g_fix=f; Res r=run(s); printf("%-52s %-5s max tilt %6.1f deg  max xy %5.2f m  s_rp<0.02: total %5.0f ms, longest %4.0f ms, |p| after 1.6 s %.3f rad/s\n",n,f?"FIXED":"PR",(double)r.max_tilt,(double)r.max_pos,(double)r.zero_ms,(double)r.zero_run,(double)r.rp_err_int);} }
int main(int c,char**v){
  g_fix=1; for(float h:{.15f,.137f,.1f}) for(float gm:{.9f,.8f,.7f}){ Scn s; s.hover=h; s.g1=matrix::Vector3f(1757,1640,205); s.g2=2; s.tau=.033f; s.gain_m0=gm; s.weak_t=1.3f; s.T=6; Res r=run(s); printf("floor %.2f hover %.3f weak motor %.1f: learned gain min %.2f, max tilt %.1f, max xy %.2f\n",(double)IndiAllocator::kGainMinModelState,(double)h,(double)gm,(double)r.gmin,(double)r.max_tilt,(double)r.max_pos); }
}
