#include "sim.hpp"
#include <complex>
#include "../compat.hpp"
typedef std::complex<double> C;
// delivered torque/thrust equals the law output when unsaturated; and ERPM_DLY / filters reach the motors
static void syncT(){ Cfg c; Sim s(c); s.configure(); s.enter(); s.traj.timestamp_us=1; s.traj.position_m=Vector3f(1,1,-.3f); s.traj.velocity_m_s=Vector3f(NAN,NAN,NAN); s.traj.acceleration_m_s2=Vector3f(NAN,NAN,NAN); s.traj.yaw_rad=.2f; double e=0,et=0,raw=0; int n=0; for(int i=0;i<800*5;i++){ V4 um=s.u; s.step(); if(i>20&&!s.out.allocation.saturated){ auto b=s.cyc.allocator().effectiveness()*s.out.allocation.u_state; for(int k=0;k<3;k++) e=std::max(e,(double)fabsf(b(k,0)-s.out.rate.torque_cmd(k))); et=std::max(et,(double)fabsf(-b(3,0)-s.pout.thrust)); auto r=s.cyc.allocator().effectiveness()*s.u; for(int k=0;k<3;k++) raw=std::max(raw,(double)fabsf(b(k,0)-(r(k,0)+s.out.rate.torque_increment(k)))); n++; } }
 printf("unsaturated cycles %d: max |B u_state - torque_cmd| %.2e, max |thrust - target| %.2e, max difference to raw-base law (B u_raw + Delta) %.3f\n",n,e,et,raw); }
// rate loop frequency response against the analytic closed loop
static void fr(int ax,double w,float lead){ const float fs=2000,dt=1/fs,K=10,ta=.05f; float G1=ax==2?12.43f:176.5f,G2=ax==2?.1565f:0; IndiRateControl rc; rc.setGainK(Vector3f(K,K,K)); rc.setG1(Vector3f(176.5f,175.7f,12.43f)); rc.setG2Yaw(.1565f); rc.setActuatorTimeConstant(ta); rc.setActuatorBlendTimeConstant(1); rc.setFilterCutoffs(40,20); rc.setLeadScale(lead); setIncLimit(rc,1,0); IndiRateControl::MotorVector m; m.setAll(.5f); rc.resetToSteadyState(Vector3f(),Vector3f(),m,true,dt);
 math::LowPassFilter2p<float> lp; AlphaFilter<float> al; lp.set_cutoff_frequency(fs,40); al.setCutoffFreq(fs,20); al.reset(0); float r=0,u=0,fp=0; Vector3f cmd; const double A=.02; C acc=0; double T0=20*2*M_PI/w, T1=T0+10*2*M_PI/w; int N=(int)(T1*fs), n=0; for(int i=0;i<N;i++){ double t=i*dt; float ud=(cmd(ax)-u)/ta; float un=u+(cmd(ax)-u)*(1-expf(-dt/ta)); ud=(un-u)/dt; r+=(G1*.5f*(u+un)+G2*ud)*dt; u=un; float f=lp.apply(r), a=al.update((f-fp)/dt); fp=f; Vector3f rate,af,sp,tm; rate(ax)=r; af(ax)=a; sp(ax)=A*sin(w*t); tm(ax)=u; rc.setMeasuredTorque(tm,true); rc.setMotorState(m); cmd=rc.update(rate,sp,af,cmd,dt,false,false); if(t>=T0){ acc+=C(r,0)*std::exp(C(0,-w*t)); n++; } }
 C H=2.0*acc/(double)n/C(0,-1)/A; C s(0,w); double c=lead*K*ta; double wc=2*M_PI*40; C H2=wc*wc/(s*s+std::sqrt(2.)*wc*s+wc*wc)/(1.+s/(2*M_PI*20)); C Asp=1./(1.+.03*s); 
 // u(1/A + c H) = G^-1 (K(rsp-r)+c s Asp rsp); omega_dot = G u
 C den=s*((double)ta*s+1.+c*H2)+(double)K; C an=((double)K+c*s*Asp)/den; C id=(double)K/(s+(double)K);
 printf("axis %d w %5.1f lead %.0f: sim |H| %.3f arg %6.1f | derived %.3f %6.1f | ideal K/(s+K) %.3f %6.1f\n",ax,w,lead,std::abs(H),std::arg(H)*57.3,std::abs(an),std::arg(an)*57.3,std::abs(id),std::arg(id)*57.3); }
int main(){ syncT(); for(int ax:{0,2}) for(double w:{3.,10.,25.}) for(float l:{0.f,1.f}) fr(ax,w,l); }
