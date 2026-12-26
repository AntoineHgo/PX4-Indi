// latch cases of the allocator saturation spec: a measured motor state above the learnt gain must not take the room
// of the increments, and a measured state above the gain must not change the unsaturated command. Exit code 1 on a fail.
#include <cstdio>
#include <cmath>
#include "IndiAllocator.hpp"
#include "sim.hpp"
bool g_nohold = false, g_fix = false;
static int fails = 0;
static void check(const char *name, bool ok, double a, double b) { printf("%-4s %-60s %9.5f vs %9.5f\n", ok ? "ok" : "FAIL", name, a, b); fails += !ok; }
int main() {
  // allocator alone: gain 0.8, measured 0.95 (above gain) on every motor, roll +0.1 requested at the base collective
  const float px[4] = {1, -1, 1, -1}, py[4] = {1, -1, -1, 1}, km[4] = {1, 1, -1, -1};
  ActuatorEffectiveness::EffectivenessMatrix E; E.setZero();
  for (int i = 0; i < 4; i++) { float x = px[i] * .13f, y = py[i] * .2f; E(0, i) = -y; E(1, i) = x; E(2, i) = km[i] * .05f; E(5, i) = -1.f; }
  IndiAllocator a; a.setEffectiveness(E, 4, 4, 0);
  V4 g; g.setAll(.8f); V4 hi; hi.setAll(.95f); a.resetGain(hi, g);
  auto run = [&](V4 base, float roll, float yaw) {
    IndiAllocator::Input in; in.u_meas = base; in.u_meas_valid = true; in.torque_increment[0] = roll; in.torque_increment[2] = yaw;
    return a.allocate(in); };
  { auto o = run(hi, .1f, 0.f); V4 c = a.effectiveness() * o.u_state;
    check("all motors 0.95 over gain 0.8, roll +0.1: roll scale", o.scale_roll_pitch > .99f, (double)o.scale_roll_pitch, 1.);
    check("all motors 0.95 over gain 0.8, roll +0.1: delivered roll", fabsf(c(0) - .1f) < 1e-3f, (double)c(0), .1); }
  { V4 b; b.setAll(.5f); b(1) = .95f; V4 bc = b; bc(1) = .8f; auto o = run(b, -.1f, .02f); V4 c = a.effectiveness() * o.u_state, c0 = a.effectiveness() * bc;
    check("one motor 0.95 over gain, roll -0.1: roll scale", o.scale_roll_pitch > .99f, (double)o.scale_roll_pitch, 1.);
    check("one motor 0.95 over gain, roll -0.1: roll change on the clamped base", fabsf(c(0) - c0(0) + .1f) < 1e-3f, (double)(c(0) - c0(0)), -.1); }
  // cycle: gain 0.8 with measured 0.95 on every motor, an unsaturated command must deliver the torque the rate law asked for
  Cfg cfg; cfg.hover = .15f; Sim s(cfg); s.configure(); s.enter(); s.cyc.allocator().resetGain(hi, g); V4 mixed; mixed.setAll(.95f);
  s.dist_ang = Vector3f(15.f, 0, 0);
  double worst = 0; int used = 0;
  for (int k = 0; k < 400; k++) { s.u = mixed; s.step(); V4 c = s.cyc.allocator().effectiveness() * s.out.allocation.u_state;
    if (!s.out.allocation.saturated) { worst = fmax(worst, fabs(c(0) - s.out.rate.torque_cmd(0))); used++; } }
  printf("cycle: %d unsaturated steps, max |B u_state - torque_cmd| roll %.2e\n", used, worst);
  check("cycle, all motors 0.95 over gain 0.8: some unsaturated steps", used > 20, used, 20);
  check("cycle, all motors 0.95 over gain 0.8: delivered roll = rate law roll", worst < 1e-4, worst, 0.);
  return fails ? 1 : 0;
}
