commit1 6ff1fd6d0c; tests all pass; check_format clean

# C8E (6ff1fd6d0c) and C9 (95a591312a) notes
- setLimits velocity args: only caller is IndiPositionLoop::setConfig, reached from IndiControlCycle::setPositionConfig after isValidPositionConfig (velocity limits finite and > 0), and from the ctor with Config() defaults 12/3/1.5. So the veto never fired; production output unchanged.
- Orphan comment lines re-flowed; MC_INDI_ACT_TC yaml text updated.
- Tests (build s482): IndiAccelControl 52, IndiRateControl 83, IndiAllocator 41, IndiControlCycle 77, IndiPositionLoop 66, IndiRateLoop 28, MeasuredRotor 15, ModeActivation 19, ArmingCheckEvents 4, EstimatorResets 5, SetpointHold 14, AttitudeControl 21, AttitudeControlMath 3, PositionControl 17, ControlMath 9: all pass. make check_format clean.
- C9: Euler vs exp (S2) already unified in code (both exp); docs now state it. CA_ROTOR_W_MAX is not read by the module, not listed.
- x500 ESC_FB 1/2 need a JointStatePublisher the x500 model lacks, so example uses echo (0).
- Unverified: x500 param set not flown; Return mode as commander fallback read from failsafe.cpp only; prettier not run (npx absent); SDLOG_PROFILE 57 from logged_topics.cpp.
