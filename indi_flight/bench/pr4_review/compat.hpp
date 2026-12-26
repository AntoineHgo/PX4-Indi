#pragma once
// the torque increment limit exists only in trees that still have MC_INDI_INC_MAX
template<class C> auto setIncMax(C &c, float v, int) -> decltype(c.max_increment = v, void()) { c.max_increment = v; }
template<class C> void setIncMax(C &, float, long) {}
template<class C> auto setIncLimit(C &c, float v, int) -> decltype(c.setMaxIncrement(v), void()) { c.setMaxIncrement(v); }
template<class C> void setIncLimit(C &, float, long) {}
