#include <cstdio>
#include <initializer_list>
#include "MeasuredRotor.hpp"
#include "IndiControlCycle.hpp"
bool g_nohold=false; bool g_fix=false;
// readiness of the mode with DroneCAN telemetry (one publish per round, as in esc_rate): the module class
// RotorSpeedReadiness against the rule it replaced (all valid now, or in the mode within 100 ms).
// Module runs every 10 ms while the mode is not active, every 2.5 ms while active. Needs a tree with the class.
struct Res { double inactive, active; int drops_old, drops_new; double unready_old_ms, unready_new_ms; };
Res run(float f, uint64_t loss_us, bool second_motor_loss = false) {
  MeasuredRotor m; m.setOmegaMax(1000); m.setFrozenWindow(.5f); RotorSpeedReadiness rr;
  uint64_t T=(uint64_t)(1e6f/f), ts[4]={}, next[4]; for(int i=0;i<4;i++) next[i]=1000000+i*T/5;
  MeasuredRotor::Input pub; unsigned seen=0; uint16_t cnt=0; uint64_t last_valid=0; Res r{}; long ni=0,vi=0,na=0,va=0; bool po=true,pn=true;
  for(uint64_t now=1000000; now<9000000; now+=2500){
    for(int i=0;i<4;i++) while(next[i]<=now){ ts[i]=next[i]; next[i]+=T; if(seen&(1u<<i)){ seen=0; cnt++; for(int j=0;j<4;j++){pub.sample_time_us[j]=ts[j]; pub.rpm[j]=6000+(ts[j]/1000)%7; pub.online[j]=ts[j]>0; pub.command[j]=.4f;} pub.esc_counter=cnt; } seen|=1u<<i; }
    const bool active = now>=4000000; if(!active && (now%10000)) continue;
    MeasuredRotor::Input in=pub; in.now_us=now; in.armed=true;
    if(loss_us && now>=6000000 && now<6000000+loss_us) in.online[1]=false;
    if(second_motor_loss && now>=6000000+loss_us+20000 && now<6000000+2*loss_us+20000) in.online[2]=false;
    auto res=m.update(in); rr.update(now,res.usable); if(res.valid) last_valid=now;
    const bool o = res.valid || (active && last_valid && now-last_valid<100000);
    const bool n = rr.ready(now, active, 100000);
    if(now<2000000) continue;
    if(!active){ni++; vi+=n;} else { if(now<4200000) continue; na++; va+=n; r.drops_old+=po&&!o; r.drops_new+=pn&&!n; r.unready_old_ms+=o?0:2.5; r.unready_new_ms+=n?0:2.5; po=o; pn=n; }
  }
  r.inactive=100.*vi/ni; r.active=100.*va/na; return r;
}
int main(){
  for(float f:{40.f,50.f,60.f,75.f,80.f,90.f,100.f,125.f,200.f,500.f}){ Res r=run(f,0);
    printf("%3.0f Hz: ready inactive %5.1f %%, active %5.1f %% | old rule in mode: unready %6.1f ms, %3d drops | new: unready %6.1f ms, %d drops\n",(double)f,r.inactive,r.active,r.unready_old_ms,r.drops_old,r.unready_new_ms,r.drops_new); }
  for(uint64_t d:{20000,50000,90000,97500,110000,300000}){ Res r=run(200,d);
    printf("200 Hz, one motor lost %3llu ms: unready old %6.1f ms, new %6.1f ms\n",(unsigned long long)d/1000,r.unready_old_ms,r.unready_new_ms); }
  for(uint64_t d:{20000,40000,60000}){ Res r=run(200,d,true);
    printf("200 Hz, two motors in turn %2llu ms each, 20 ms apart: unready old %6.1f ms, new %6.1f ms\n",(unsigned long long)d/1000,r.unready_old_ms,r.unready_new_ms); }
}
