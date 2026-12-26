// lead reviewer's own check: PR allocator, single calls and a motor-lag loop, stock sequential desaturation beside it
#include <cstdio>
#include <cmath>
#include "IndiAllocator.hpp"
using V4 = IndiAllocator::Vector4f;
static const float px[4] = {1, -1, 1, -1}, py[4] = {1, -1, -1, 1}, km[4] = {1, 1, -1, -1};
int main() {
  ActuatorEffectiveness::EffectivenessMatrix E; E.setZero();
  for (int i = 0; i < 4; i++) { float x = px[i] * .13f, y = py[i] * .2f; E(0, i) = -y; E(1, i) = x; E(2, i) = km[i] * .05f; E(5, i) = -1.f; }
  IndiAllocator a; bool ok = a.setEffectiveness(E, 4, 4, 0);
  V4 one; one.setAll(1.f); a.resetGain(one * .5f);
  auto call = [&](const char *n, V4 base, float dr, float dp, float dy, float dT) {
    IndiAllocator::Input in; in.u_meas = base; in.u_meas_valid = true; in.torque_increment[0] = dr; in.torque_increment[1] = dp; in.torque_increment[2] = dy; in.thrust_z_increment = dT;
    auto o = a.allocate(in); V4 c0 = a.effectiveness() * base, c1 = a.effectiveness() * o.u_state;
    printf("%-44s base[%.2f %.2f %.2f %.2f] tau0 r%.2f y%.2f -> s_rp %.3f s_yaw %.3f s_T %.3f  tau r%.3f p%.3f y%.3f T%.3f\n", n, (double)base(0), (double)base(1), (double)base(2), (double)base(3), (double)c0(0), (double)c0(2), (double)o.scale_roll_pitch, (double)o.scale_yaw, (double)o.scale_thrust, (double)c1(0), (double)c1(1), (double)c1(2), (double)-c1(3));
    return o; };
  printf("geometry ok %d\n", ok);
  V4 h; h.setAll(.5f); V4 y; y(0) = y(1) = 1; y(2) = y(3) = 0;
  call("hover, roll +0.3", h, .3f, 0, 0, 0);
  call("yaw-saturated base, roll +0.3", y, .3f, 0, 0, 0);
  call("yaw-saturated base, roll +0.3, yaw -0.5", y, .3f, 0, -.5f, 0);
  // same absolute target from a zero base
  V4 z; z.zero(); V4 c = a.effectiveness() * y;
  call("zero base, same target as line 2", z, c(0) + .3f, c(1), c(2), c(3));
  // roll reversal at a thrust drop, 30 ms motor lag, 1 kHz, ideal measurement
  auto run = [&](bool zero) { V4 u; V4 b = V4(); IndiAllocator::Matrix4f Bi; matrix::inv(a.effectiveness(), Bi);
    V4 t; t(0) = .4f; t(1) = 0; t(2) = 0; t(3) = -.5f; u = Bi * t; printf("%s:", zero ? "zero base " : "PR base   ");
    for (int k = 0; k <= 500; k++) { V4 base = zero ? z : u; V4 c = a.effectiveness() * base; IndiAllocator::Input in; in.u_meas = base; in.u_meas_valid = true;
      in.torque_increment[0] = -.4f - c(0); in.torque_increment[1] = -c(1); in.torque_increment[2] = -c(2); in.thrust_z_increment = -.12f - c(3);
      auto o = a.allocate(in); V4 cc = a.effectiveness() * o.u_state; if (k == 0 || k == 20 || k == 100 || k == 500) printf("  t=%dms roll cmd %+.3f s_rp %.2f", k, (double)cc(0), (double)o.scale_roll_pitch);
      u += (o.u_state - u) * (.001f / .03f); } printf("\n"); (void)b; };
  run(false); run(true);
}
