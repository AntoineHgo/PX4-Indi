#include "sim.hpp"
// E15 heading reset: attitude and local position arrive in the same Run(): runPosition() first, then onAttitudeReset() in runRate()
static void reset(bool same_run,float dpsi,float wind){ Cfg c; Sim s(c); s.configure(); s.enter(); s.dist_acc=Vector3f(wind,0,0); for(int i=0;i<800*12;i++) s.step(); while(s.k%8!=7) s.step();
  float tilt0=s.tilt(); Quatf dq(AxisAnglef(Vector3f(0,0,1)*dpsi)); Dcmf R(dq);
  // the frame of the estimate rotates
  s.plant(1.f/c.fs); s.t+=1.f/c.fs; s.k++; s.q=dq*s.q; s.v=R*s.v; Vector3f p0=s.p; s.dist_acc=R*s.dist_acc; uint64_t att_ts=s.now()-500; 
  for(int i=0;i<3;i++){ float f=s.lp[i].apply(s.w(i)); float d=(f-s.wprev[i])*c.fs; s.wprev[i]=f; s.wf(i)=f; s.af(i)=s.al[i].update(d);} 
  auto pos=[&]{ SetpointHold::Reset r; r.delta_heading_rad=dpsi; r.heading_changed=true; r.local_position_timestamp_us=att_ts; s.cyc.onLocalPositionReset(r); IndiControlCycle::PositionInput pi; pi.now_us=s.now(); pi.position_m=s.p; pi.velocity_m_s=s.v; pi.q=s.q; pi.specific_force_body_m_s2=s.f_b; pi.dt_s=.01f; s.pout=s.cyc.updatePosition(pi); };
  if(same_run){ pos(); s.cyc.onAttitudeReset(dq,att_ts);} else { s.cyc.onAttitudeReset(dq,att_ts); pos(); }
  IndiControlCycle::RateInput ri; ri.q=s.q; ri.omega_rad_s=s.wf; ri.omega_dot_rad_s2=s.af; ri.u_meas=s.u; for(int i=0;i<4;i++) ri.rpm_usable[i]=true; ri.dt_s=1.f/c.fs; ri.now_us=s.now(); s.out=s.cyc.updateRate(ri); s.u_cmd=s.out.allocation.u_cmd;
  float mr=s.out.rate.rate_setpoint_rad_s.norm(), mw=0, sat=0; float yaw0=Eulerf(s.q).psi(), dy=0, dtl=0; for(int i=0;i<1600;i++){ s.step(); mr=std::max(mr,s.out.rate.rate_setpoint_rad_s.norm()); mw=std::max(mw,s.w.norm()); dy=std::max(dy,fabsf(wrap_pi(Eulerf(s.q).psi()-yaw0))); dtl=std::max(dtl,fabsf(s.tilt()-tilt0)); sat+=s.out.allocation.saturated; }
  printf("%s, reset %.0f deg, hover tilt %.1f: peak rate setpoint %.2f rad/s, peak rate %.2f rad/s, yaw excursion %.1f deg, tilt change %.1f deg\n",same_run?"position first (module order)":"attitude first",dpsi*57.3,tilt0,mr,mw,dy*57.3,dtl); }
int main(){ for(float w: {0.f,3.5f}) for(float d: {(float)M_PI/6,(float)M_PI/2}) for(bool b: {true,false}) reset(b,d,w); }
