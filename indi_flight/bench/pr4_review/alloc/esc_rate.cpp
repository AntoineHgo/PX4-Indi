#include <cstdio>
#include <initializer_list>
#include "MeasuredRotor.hpp"
#include "IndiControlCycle.hpp"
bool g_nohold=false; bool g_fix=false;
// DroneCAN: esc.cpp publishes once per round, when an ESC index repeats. Each ESC sends Status at rate f with a phase
int main(){
  for(float f:{40.f,50.f,55.f,60.f,75.f,100.f,125.f,200.f}){
    MeasuredRotor m; m.setOmegaMax(1000); m.setFrozenWindow(.5f);
    uint64_t T=(uint64_t)(1e6f/f); uint64_t ph[4]={0,T/5,T*2/5,T*3/5};
    MeasuredRotor::Input in; in.armed=true; uint64_t ts[4]={}; MeasuredRotor::Input pub; bool have=false; unsigned seen=0; uint16_t cnt=0; uint64_t next[4]; for(int i=0;i<4;i++) next[i]=1000000+ph[i];
    long n=0,valid=0; long us[4]={}; float usable_time[4]={},w[4]={}; long meas[4]={}; uint64_t last_valid=0, maxgap=0;
    for(uint64_t now=1000000; now<11000000; now+=2500){
      for(int i=0;i<4;i++) while(next[i]<=now){ ts[i]=next[i]; next[i]+=T; if(seen&(1u<<i)){ seen=0; cnt++; for(int j=0;j<4;j++){pub.sample_time_us[j]=ts[j]; pub.rpm[j]=6000+(ts[j]/1000)%7; pub.online[j]=ts[j]>0; pub.command[j]=.4f;} pub.esc_counter=cnt; have=true;} seen|=1u<<i; }
      if(!have) continue; pub.now_us=now; pub.armed=true; auto r=m.update(pub); if(now<2000000) continue; n++; valid+=r.valid; if(r.valid){ if(last_valid&&now-last_valid>maxgap)maxgap=now-last_valid; last_valid=now; }
      for(int i=0;i<4;i++){ us[i]+=r.usable[i]; if(r.usable[i]){usable_time[i]+=.0025f; if(usable_time[i]>=IndiControlCycle::kRecoveryHold_s) w[i]=fminf(w[i]+.0025f/IndiControlCycle::kRecoveryBlend_s,1);} else {usable_time[i]=0;w[i]=0;} meas[i]+=(w[i]>=1);} }
    printf("ESC status %3.0f Hz: all valid %5.1f %% of cycles (longest gap %5.1f ms) | usable %% %3.0f %3.0f %3.0f %3.0f | measured in use %% %3.0f %3.0f %3.0f %3.0f\n",(double)f,100.*valid/n,maxgap/1e3,100.*us[0]/n,100.*us[1]/n,100.*us[2]/n,100.*us[3]/n,100.*meas[0]/n,100.*meas[1]/n,100.*meas[2]/n,100.*meas[3]/n);
  }
}
