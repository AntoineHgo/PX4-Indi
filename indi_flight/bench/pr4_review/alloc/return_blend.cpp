#include <cstdio>
#include <initializer_list>
#include "IndiControlCycle.hpp"

// trees without u_state_feedback print NaN
template<class O> auto stateFeedback(const O &o, int) -> decltype(o.u_state_feedback(0)) { return o.u_state_feedback(0); }
template<class O> float stateFeedback(const O &, long) { return NAN; }
bool g_nohold=false,g_fix=false;
// one motor loses rpm for 25 ms; exact actuator model; thrust demand steps when the blend starts
int main(){ IndiControlCycle c; ActuatorEffectiveness::EffectivenessMatrix e; e.setZero(); float px[4]={.174f,-.174f,.174f,-.174f},py[4]={.174f,-.174f,-.174f,.174f},km[4]={.05f,.05f,-.05f,-.05f};
 for(int i=0;i<4;i++){e(0,i)=-6.5f*py[i];e(1,i)=6.5f*px[i];e(2,i)=6.5f*km[i];e(5,i)=-6.5f;} c.allocator().setEffectiveness(e,4,4,0); c.allocator().setActuatorModel(.02f,0);
 IndiRateLoop::Config rc; rc.g1=matrix::Vector3f(176.5f,175.7f,12.43f); rc.g2_yaw_rad_s=.1565f; rc.actuator_time_constant_s=.02f; rc.measurement_delay_samples=0; c.setRateConfig(rc);
 IndiPositionLoop::Config pc; pc.hover_thrust=.3f; c.setPositionConfig(pc);
 IndiControlCycle::EntryState es; es.now_us=1000000; IndiAllocator::Vector4f u; u.setAll(.3f); es.u_meas=u; es.specific_force_body_m_s2=matrix::Vector3f(0,0,-9.81f); c.enter(es); uint64_t now=1000000; float az=-9.81f; float worst=0;
 for(int k=0;k<800;k++){ now+=1250; float t=k*.00125f; IndiControlCycle::RateInput ri; ri.u_meas=u; for(bool&b:ri.rpm_usable)b=true; ri.rpm_usable[0]=!(t>=.3f&&t<.325f); ri.dt_s=.00125f; ri.now_us=now;
  if(k%8==0){IndiControlCycle::PositionInput pi; pi.now_us=now; pi.position_m.zero(); pi.velocity_m_s.zero(); if(t>.37f) pi.velocity_m_s(2)=2.f; pi.specific_force_body_m_s2=matrix::Vector3f(0,0,-9.81f*u(0)/.3f); c.updatePosition(pi);} auto o=c.updateRate(ri);
  if(k%10==0&&t>=.29f&&t<.52f) printf("t %.3f true u0 %.3f state used for motor 0 %.3f (error %+.3f) | roll torque fed back %+.3f, true 0 | cmd %.2f %.2f %.2f %.2f\n",(double)t,(double)u(0),(double)stateFeedback(o,0),(double)(stateFeedback(o,0)-u(0)),(double)o.allocation.torque_meas[0],(double)o.allocation.u_cmd(0),(double)o.allocation.u_cmd(1),(double)o.allocation.u_cmd(2),(double)o.allocation.u_cmd(3));
  for(int i=0;i<4;i++) u(i)+=(o.allocation.u_cmd(i)-u(i))*(1-expf(-.00125f/.02f)); } }
