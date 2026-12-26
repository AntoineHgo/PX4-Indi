#include "sim.hpp"
// wind + weak motor + thrust model error: steady state offsets, signs of all axes
int main(){ for(int k=0;k<3;k++){ Cfg c; Sim s(c); s.pc.hover_thrust=k==1?.4f:.5f; s.configure(); s.q=Quatf(Eulerf(0,0,2.f)); s.enter(); s.dist_acc=k==2?Vector3f(2,-1.5f,1.f):Vector3f(); s.dist_ang=Vector3f(5,-4,.5f); for(int i=0;i<800*40;i++) s.step(); printf("case %d: p %.3f %.3f %.3f v %.3f tilt %.2f yaw %.3f thrust %.3f\n",k,s.p(0),s.p(1),s.p(2),s.v.norm(),s.tilt(),Eulerf(s.q).psi(),s.pout.thrust); }
 // landed: torque command goes to zero, thrust still follows
 Cfg c; Sim s(c); s.configure(); s.enter(); for(int i=0;i<100;i++) s.step(); s.landed=true; s.w=Vector3f(.3f,0,0); for(int i=0;i<400;i++) s.step(); printf("landed: torque_cmd %.4f %.4f %.4f, thrust %.3f\n",s.out.rate.torque_cmd(0),s.out.rate.torque_cmd(1),s.out.rate.torque_cmd(2),-s.out.thrust_setpoint(2)); }
