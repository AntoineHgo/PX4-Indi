############################################################################
#
#   Copyright (c) 2026 PX4 Development Team. All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
# 1. Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright
#    notice, this list of conditions and the following disclaimer in
#    the documentation and/or other materials provided with the
#    distribution.
# 3. Neither the name PX4 nor the names of its contributors may be
#    used to endorse or promote products derived from this software
#    without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS
# OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED
# AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
#
############################################################################

add_subdirectory(IndiAccelControl)
add_subdirectory(IndiRateControl)

px4_add_library(IndiControlLogic
	EstimatorResets.hpp
	IndiAllocator.cpp
	IndiAllocator.hpp
	IndiControlCycle.cpp
	IndiControlCycle.hpp
	IndiPositionLoop.cpp
	IndiPositionLoop.hpp
	IndiRateLoop.cpp
	IndiRateLoop.hpp
	MeasuredRotor.cpp
	MeasuredRotor.hpp
	ArmingCheckEvents.hpp
	ModeActivation.hpp
	SetpointHold.cpp
	SetpointHold.hpp
	TouchdownState.hpp
)
target_compile_options(IndiControlLogic PRIVATE ${MAX_CUSTOM_OPT_LEVEL})
target_include_directories(IndiControlLogic PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_link_libraries(IndiControlLogic
	PUBLIC
		ActuatorEffectiveness
		AttitudeControl
		IndiAccelControl
		IndiRateControl
		PositionControl
	PRIVATE
		mathlib
)

px4_add_module(
	MODULE modules__mc_indi_control
	MAIN mc_indi_control
	SRCS
		McIndiControl.cpp
		McIndiControl.hpp
	MODULE_CONFIG
		mc_indi_control_params.yaml
	DEPENDS
		IndiControlLogic
		VehicleActuatorEffectiveness
		mathlib
		px4_work_queue
)

px4_add_unit_gtest(SRC MeasuredRotorTest.cpp LINKLIBS IndiControlLogic)
px4_add_unit_gtest(SRC ModeActivationTest.cpp LINKLIBS IndiControlLogic)
px4_add_unit_gtest(SRC ArmingCheckEventsTest.cpp LINKLIBS IndiControlLogic)
px4_add_unit_gtest(SRC IndiAllocatorTest.cpp LINKLIBS IndiControlLogic ControlAllocation)
px4_add_unit_gtest(SRC IndiPositionLoopTest.cpp LINKLIBS IndiControlLogic)
px4_add_unit_gtest(SRC IndiRateLoopTest.cpp LINKLIBS IndiControlLogic)
px4_add_functional_gtest(SRC IndiAllocatorEffectivenessTest.cpp LINKLIBS IndiControlLogic ControlAllocation VehicleActuatorEffectiveness)
px4_add_unit_gtest(SRC EstimatorResetsTest.cpp LINKLIBS IndiControlLogic)
px4_add_unit_gtest(SRC SetpointHoldTest.cpp LINKLIBS IndiControlLogic)
px4_add_unit_gtest(SRC IndiControlCycleTest.cpp LINKLIBS IndiControlLogic)
