#include "sim.hpp"
// E1: max_increment = INC_MAX*dt. Open loop slope: constant large rate error, a_f = 0 (torque does not move the vehicle: worst case, pure slope)
static void slope(float fs, float incmax){
  IndiRateControl rc; rc.setGainK(Vector3f(10,10,10)); rc.setG1(Vector3f(176.5f,175.7f,12.43f)); rc.setG2Yaw(0); rc.setActuatorTimeConstant(.05f); rc.setActuatorBlendTimeConstant(1.f);
  rc.setFilterCutoffs(40,20); rc.setLeadScale(0); rc.setMeasurementDelaySamples(1); rc.setMaxIncrement(incmax/fs);
  float dt=1/fs, u=0; Vector3f cmd; IndiRateControl::MotorVector m; m.setAll(.5f); rc.resetToSteadyState(Vector3f(),Vector3f(),m,true,dt); float t10=0,cmd10=0;
  const float T=0.1f; int n=(int)(T*fs); for(int i=0;i<n;i++){ rc.setMeasuredTorque(Vector3f(u,0,0),true); rc.setMotorState(m); cmd=rc.update(Vector3f(),Vector3f(1000,0,0),Vector3f(),cmd,dt,false,false); u+=(cmd(0)-u)*(1-expf(-dt/.05f)); }
  printf("fs %5.0f INC_MAX %5.0f /s: bound per cycle %.4f, cmd after 0.1 s %.4f -> mean slope %.2f /s (documented limit %.0f /s)\n",fs,incmax,incmax/fs,cmd(0),cmd(0)/T,incmax);
}
static void upset(float fs){ Cfg c; c.fs=fs; Sim s(c); s.configure(); s.q=Quatf(Eulerf(math::radians(0.f),0,0)); s.enter(); 
  s.w=Vector3f(8.f,0,0); // impulsive roll upset (collision/gust)
  float maxt=0; double tset=-1; for(int i=0;i<(int)(fs*4);i++){ s.step(); maxt=std::max(maxt,s.tilt()); if(tset<0&&s.t>.1&&s.tilt()<5&&fabsf(s.w(0))<.5f) tset=s.t; }
  printf("fs %5.0f roll upset 8 rad/s: bound %.3f max tilt %.1f deg, settled %.2f s, final tilt %.1f\n",fs,800/fs,maxt,tset,s.tilt()); }
static void yawstep(float fs){ Cfg c; c.fs=fs; Sim s(c); s.configure(); s.enter(); s.traj.timestamp_us=1; s.traj.position_m=Vector3f(0,0,0); s.traj.velocity_m_s=Vector3f(NAN,NAN,NAN); s.traj.acceleration_m_s2=Vector3f(NAN,NAN,NAN); s.traj.yaw_rad=1.5f; float mx=0; double t90=-1; for(int i=0;i<(int)(fs*6);i++){ s.step(); float y=Eulerf(s.q).psi(); mx=std::max(mx,y); if(t90<0&&y>1.35f) t90=s.t; }
  printf("fs %5.0f yaw step 1.5 rad: t90 %.2f s, max %.3f\n",fs,t90,mx);}
int main(){ for(float fs: {400.f,800.f,1000.f,2000.f,4000.f,8000.f}) slope(fs,800); slope(800,8); slope(800,80); slope(8000,80); for(float fs: {400.f,800.f,1000.f,2000.f,4000.f,8000.f}) upset(fs); for(float fs: {400.f,800.f,2000.f,4000.f,8000.f}) yawstep(fs); }
