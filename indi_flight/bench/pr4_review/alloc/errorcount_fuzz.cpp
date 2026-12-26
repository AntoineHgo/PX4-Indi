#include <cstdio>
#include <initializer_list>
#include "MeasuredRotor.hpp"
#include "IndiControlCycle.hpp"
bool g_nohold=false,g_fix=false;
// a tree without the connection type ignores it
template<class T> auto set_dshot(T &in,bool d,int) -> decltype(in.dshot,void()){ in.dshot=d; }
template<class T> void set_dshot(T &,bool,long){}
int main(){
  // DroneCAN esc_errorcount that rises by one per report while rpm is good, 200 Hz; then the same as DShot
  for(int dshot=0;dshot<2;dshot++){
  MeasuredRotor m; m.setOmegaMax(1000); m.setFrozenWindow(.5f); MeasuredRotor::Input in; in.armed=true; set_dshot(in,dshot,0); long n=0,v=0;
  for(int k=1;k<2000;k++){ in.now_us=k*2500ull; if(k%2==0){ in.esc_counter++; for(int i=0;i<4;i++){in.sample_time_us[i]=in.now_us; in.rpm[i]=6000+k%5; in.online[i]=true; in.command[i]=.4f; in.error_count[i]=in.esc_counter;} } auto r=m.update(in); if(k>100){n++; v+=r.usable[0];} }
  printf("%s: good rpm, esc_errorcount +1 per report: usable %.1f %%\n",dshot?"DShot":"not DShot",100.*v/n); }
  // NaN / range fuzz of the allocator
  IndiAllocator a; ActuatorEffectiveness::EffectivenessMatrix e; e.setZero(); float px[4]={.13f,-.13f,.13f,-.13f}, py[4]={.22f,-.20f,-.22f,.20f}, km[4]={.05f,.05f,-.05f,-.05f};
  for(int i=0;i<4;i++){ e(0,i)=-6.5f*py[i]; e(1,i)=6.5f*px[i]; e(2,i)=6.5f*km[i]; e(5,i)=-6.5f; } a.setEffectiveness(e,4,4,0);
  unsigned s=1; auto rnd=[&]{ s=s*1103515245u+12345u; return ((s>>16)&0x7fff)/32767.f; }; long bad=0, mid=0, tot=0;
  for(int k=0;k<2000000;k++){ IndiAllocator::Input q; IndiAllocator::Vector4f u,g; for(int i=0;i<4;i++){u(i)=rnd()*1.3f-.1f; g(i)=.5f+rnd()*.7f;} a.resetGain(u,g); q.u_meas=u; q.u_meas_valid=true; for(float&t:q.torque_increment) t=(rnd()-.5f)*3; q.thrust_z_increment=(rnd()-.5f)*2; if(k%50==0) q.torque_increment[k%3]=NAN; if(k%70==0) q.u_meas(k%4)=INFINITY; auto o=a.allocate(q); for(int i=0;i<4;i++) if(!(o.u_cmd(i)>=0&&o.u_cmd(i)<=1.000001f)) bad++; tot++; }
  printf("fuzz %ld allocations, outputs outside [0,1] or not finite: %ld\n",tot,bad);
  // compare B with the stock normalisation
}
