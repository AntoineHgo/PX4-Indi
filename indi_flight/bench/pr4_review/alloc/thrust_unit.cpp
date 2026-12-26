#include <cstdio>
#include <initializer_list>
#include "IndiControlCycle.hpp"
bool g_nohold=false,g_fix=false;
// all motors deliver 80 % of the command: what does the cycle publish as thrust setpoint against the command
void run(float hover){ IndiControlCycle c; ActuatorEffectiveness::EffectivenessMatrix e; e.setZero(); float px[4]={.174f,-.174f,.174f,-.174f},py[4]={.174f,-.174f,-.174f,.174f},km[4]={.05f,.05f,-.05f,-.05f};
 for(int i=0;i<4;i++){e(0,i)=-6.5f*py[i];e(1,i)=6.5f*px[i];e(2,i)=6.5f*km[i];e(5,i)=-6.5f;} c.allocator().setEffectiveness(e,4,4,0); c.allocator().setActuatorModel(.02f,0);
 IndiRateLoop::Config rc; rc.g1=matrix::Vector3f(176.5f,175.7f,12.43f); rc.g2_yaw_rad_s=.1565f; rc.actuator_time_constant_s=.02f; c.setRateConfig(rc);
 IndiPositionLoop::Config pc; pc.hover_thrust=hover; c.setPositionConfig(pc);
 IndiControlCycle::EntryState es; es.now_us=1000000; IndiAllocator::Vector4f u; u.setAll(.592f); es.u_meas=u; es.specific_force_body_m_s2=matrix::Vector3f(0,0,-9.81f); c.enter(es); IndiControlCycle::RateOutput o; uint64_t now=1000000;
 for(int k=0;k<3000;k++){ now+=1250; IndiControlCycle::RateInput ri; ri.u_meas=u; for(bool&b:ri.rpm_usable)b=true; ri.dt_s=.00125f; ri.now_us=now; if(k%8==0){IndiControlCycle::PositionInput pi; pi.now_us=now; pi.position_m.zero(); pi.velocity_m_s.zero(); pi.specific_force_body_m_s2=matrix::Vector3f(0,0,-9.81f*u(0)/.592f); c.updatePosition(pi);} o=c.updateRate(ri); for(int i=0;i<4;i++) u(i)+=(.8f*o.allocation.u_cmd(i)-u(i))*(1-expf(-.00125f/.02f)); }
 printf("hover estimate %.3f: gain %.2f command %.3f delivered %.3f published vehicle_thrust_setpoint z %.3f",(double)hover,(double)c.gain()(0),(double)o.allocation.u_cmd(0),(double)u(0),(double)o.thrust_setpoint(2));
 // no position cycle any more: after the position loss time the cycle commands the hover thrust
 for(int k=0;k<1600;k++){ now+=1250; IndiControlCycle::RateInput ri; ri.u_meas=u; for(bool&b:ri.rpm_usable)b=true; ri.dt_s=.00125f; ri.now_us=now; o=c.updateRate(ri); for(int i=0;i<4;i++) u(i)+=(.8f*o.allocation.u_cmd(i)-u(i))*(1-expf(-.00125f/.02f)); }
 printf(" | position lost: command %.3f delivered %.3f (hover delivers 0.592)\n",(double)o.allocation.u_cmd(0),(double)u(0)); }
// 0.592: estimate in delivered units, 0.740: in command units
int main(){ run(.592f); run(.74f); }
