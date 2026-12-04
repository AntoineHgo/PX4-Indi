The architecture of this work has changed, so I am closing this PR and replacing it with two stacked PRs.

The direction from the owner review: INDI is now its own flight mode, `mc_indi_control`, a self-contained external mode
that publishes the motor commands itself while it is selected. The stock modules (rate, attitude, position control,
control allocator, commander) are left at zero diff, and the module is off by default. This removes the changes to
stock code that this PR carried.

- Simulation support (rotor rpm feedback, ground truth, fault injection, scenario player, airframe): https://github.com/AntoineHgo/PX4-Indi/pull/2
- The INDI flight mode itself, stacked on the first: https://github.com/AntoineHgo/PX4-Indi/pull/3

The open review comments on this PR concerned the changes to stock modules and the integration points. They are answered
by this change, because those changes no longer exist. Please continue the review on the two new PRs. The second one lists
its known limits at the end of the description.
