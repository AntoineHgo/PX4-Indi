#pragma once
#include <cstdio>
#include <cmath>
#include <vector>
#include "IndiControlCycle.hpp"
#include "../compat.hpp"
#if __has_include("TouchdownState.hpp")
#define NEW_TOUCHDOWN_API 1
#endif
using namespace matrix;
using V4 = IndiAllocator::Vector4f;
struct Cfg { float fs=800.f; float tau_a=0.05f; float hover=0.5f; Vector3f G1{176.5f,175.7f,12.43f}; float G2=0.1565f;
  float gyro_fc=40.f, dgyro_fc=20.f; int rpm_delay=0; float notch_f=0, notch_bw=0; float rpm_echo=0; float gain=1.f; };  // gain: delivered thrust per command, hover is the delivered one
// members that not every tree has
template<class T> auto setContact(T&r,bool v,int)->decltype(void(r.ground_contact=v)){r.ground_contact=v;}
template<class T> void setContact(T&,bool,long){}
template<class T> auto setContactThrust(T&r,float v,int)->decltype(void(r.landing_contact_thrust=v)){r.landing_contact_thrust=v;}
template<class T> void setContactThrust(T&,float,long){}
struct Sim {
  Cfg c; IndiControlCycle cyc; IndiRateLoop::Config rc; IndiPositionLoop::Config pc;
  V4 u, u_cmd; Vector3f w, v, p; Quatf q; double t=0; int k=0;
  math::LowPassFilter2p<float> lp[3]; AlphaFilter<float> al[3]; float wprev[3]{}; 
  float thr=0; Vector3f f_b; Vector3f dist_acc, dist_ang; IndiControlCycle::RateOutput out; IndiPositionLoop::Output pout;
  SetpointHold::Trajectory traj; bool pos_valid=true; bool pos_run=true; bool landed=false; bool ground_contact=false, maybe_landed=false; float ground_z=NAN; bool on_ground=false, support=false; float descent_speed=.275f, contact_thrust=.08f; Vector3f wf, af;
  explicit Sim(const Cfg &cfg): c(cfg) {
    ActuatorEffectiveness::EffectivenessMatrix E; E.setZero();
    const float px[4]={.15f,-.15f,.15f,-.15f}, py[4]={.15f,-.15f,-.15f,.15f}, km[4]={.05f,.05f,-.05f,-.05f};
    for(int i=0;i<4;i++){ E(0,i)=-py[i]*6.5f; E(1,i)=px[i]*6.5f; E(2,i)=km[i]*6.5f; E(5,i)=-6.5f; }
    bool ok=cyc.allocator().setEffectiveness(E,4,4,0); if(!ok) printf("geom fail %d\n",(int)cyc.allocator().geometryStatus());
    rc.attitude_p_gain=Vector3f(6.5f,6.5f,2.8f); rc.g1=c.G1; rc.g2_yaw_rad_s=c.G2; rc.actuator_time_constant_s=c.tau_a;
    rc.measurement_delay_samples=delaySamples(0.0015f,1.f/c.fs,4); setIncMax(rc,800.f/c.fs,0); rc.gyro_cutoff_hz=c.gyro_fc; rc.gyro_derivative_cutoff_hz=c.dgyro_fc;
    pc.hover_thrust=c.hover/c.gain; pc.velocity_up_max_m_s=3; pc.velocity_down_max_m_s=1.5f;
    u.setAll(c.hover); u_cmd=u*(1.f/c.gain); q=Quatf(); f_b=Vector3f(0,0,-9.80665f);
    for(int i=0;i<3;i++){ lp[i].set_cutoff_frequency(c.fs,c.gyro_fc); al[i].setCutoffFreq(c.fs,c.dgyro_fc); al[i].reset(0); }
  }
  void configure(){ if(!cyc.setRateConfig(rc)) printf("rc bad\n"); if(!cyc.setPositionConfig(pc)) printf("pc bad\n"); cyc.allocator().setActuatorModel(rc.actuator_time_constant_s,0); }
  void enter(){ for(int i=0;i<3;i++){ lp[i].reset(w(i)); wprev[i]=w(i);} IndiControlCycle::EntryState s; s.now_us=now(); s.q=q; s.omega_rad_s=w; s.position_m=p; s.specific_force_body_m_s2=f_b; s.u_meas=u; s.dt_s=1.f/c.fs;
    for(int i=0;i<100;i++) cyc.sampleSpecificForce(f_b,0.004f); cyc.enter(s); }
  uint64_t now() const { return (uint64_t)(1000000+t*1e6); }
  void plant(float dt){ // sub-steps
    const int n=4; float h=dt/n; for(int s=0;s<n;s++){ V4 ud=(u_cmd*c.gain-u)*(1.f/c.tau_a); Vector<float,4> tq=cyc.allocator().effectiveness()*u, tqd=cyc.allocator().effectiveness()*ud;
      Vector3f wd(c.G1(0)*tq(0),c.G1(1)*tq(1),c.G1(2)*tq(2)+c.G2*tqd(2)); wd+=dist_ang; if(support){ wd.setZero(); w.setZero(); } u+=ud*h; w+=wd*h; q=q*Quatf(AxisAnglef(w*h)); q.normalize();
      float m=(u(0)+u(1)+u(2)+u(3))/4; f_b=Vector3f(0,0,-9.80665f/c.hover*m)+Dcmf(q).T()*dist_acc; Vector3f a=Dcmf(q)*f_b+Vector3f(0,0,9.80665f); on_ground=false; support=false; if(std::isfinite(ground_z)&&p(2)>=ground_z&&v(2)>=0){ on_ground=true; if(a(2)>0){ support=true; a(2)=0; f_b=Dcmf(q).T()*(a-Vector3f(0,0,9.80665f)); } v(2)=0; p(2)=ground_z; } v+=a*h; p+=v*h; if(std::isfinite(ground_z)&&p(2)>ground_z){ p(2)=ground_z; v(2)=std::min(v(2),0.f);} } }
  void step(){ float dt=1.f/c.fs; plant(dt); t+=dt; k++;
    for(int i=0;i<3;i++){ float f=lp[i].apply(w(i)); float d=(f-wprev[i])/dt; wprev[i]=f; wf(i)=f; af(i)=al[i].update(d);} 
    if(k%std::max(1,(int)(c.fs/200))==0) cyc.sampleSpecificForce(f_b,std::max(1,(int)(c.fs/200))/c.fs);
    if(pos_run && k%std::max(1,(int)(c.fs/100))==0){ IndiControlCycle::PositionInput pi; pi.now_us=now(); if(pos_valid){pi.position_m=p; pi.velocity_m_s=v;} pi.q=q; pi.specific_force_body_m_s2=f_b; pi.dt_s=.01f; traj.timestamp_us=traj.timestamp_us?now():0; pi.trajectory=traj; pi.landed=landed;
#ifdef NEW_TOUCHDOWN_API
 pi.ground_contact=ground_contact; pi.maybe_landed=maybe_landed; pi.landing_descent_speed_m_s=descent_speed;
#endif
 setContactThrust(pi,contact_thrust,0); pout=cyc.updatePosition(pi);} // default: MPC_MANTHR_MIN 
    IndiControlCycle::RateInput ri; ri.q=q; ri.omega_rad_s=wf; ri.omega_dot_rad_s2=af; ri.u_meas=u; for(int i=0;i<4;i++) ri.rpm_usable[i]=true; ri.dt_s=dt; 
#ifdef NEW_TOUCHDOWN_API
 ri.landed=landed;
#else
 ri.landed=landed||ground_contact;
#endif
 setContact(ri,ground_contact,0); ri.maybe_landed=maybe_landed; ri.now_us=now(); out=cyc.updateRate(ri); u_cmd=out.allocation.u_cmd; }
  float tilt() const { return acosf(math::constrain(Dcmf(q)(2,2),-1.f,1.f))*57.29578f; }
};
