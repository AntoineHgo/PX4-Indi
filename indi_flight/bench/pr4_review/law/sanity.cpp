#include "sim.hpp"
int main(){
  // 0. sanity hover + position step
  { Sim s{Cfg{}}; s.configure(); s.enter(); s.traj.timestamp_us=1; s.traj.position_m=Vector3f(2,0,-1); s.traj.velocity_m_s=Vector3f(NAN,NAN,NAN); s.traj.acceleration_m_s2=Vector3f(NAN,NAN,NAN); s.traj.yaw_rad=0.5f;
    for(int i=0;i<800*8;i++){ s.step(); if(i%800==0) printf("t %.1f p %.3f %.3f %.3f tilt %.2f yaw %.2f\n",s.t,(double)s.p(0),(double)s.p(1),(double)s.p(2),(double)s.tilt(),(double)Eulerf(s.q).psi()); } }
}
