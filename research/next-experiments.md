# Beyond the ballroom

These are candidate families, not active projects. First validate the discovery protocol on a tractable geometry task; expand only if it provides interpretable evidence or informative nulls.

| Family | Paired representations | Executable substrate | Candidate held-out task |
|---|---|---|---|
| E001 Electronics | Schematic, PCB netlist/layout, simulated and measured traces for the same circuit | SPICE, circuit graph and constrained layout tools | Infer a verified signal relation on an unseen topology, recognize ambiguity |
| E002 Mechanisms | CAD assemblies, calibrated motion and force measurements | Kinematics and physical simulation | Predict feasible motion for unseen geometry; distinguish mass/friction unknowns |
| E003 Symbolic dynamics | Equations, trajectories, sampled phase space | Numerical solver | Recover a reusable mapping between equations and observed behavior under changed initial conditions |
| E004 Music | Score, aligned performance event data and authorized audio | MIDI/score parser, synthesis or signal tools | Predict timing or structural relations across unfamiliar pieces; distinguish performance variability from score |
| E005 Software | Code, instrumented execution traces, telemetry | Sandbox and test runner | Reconstruct behavioral relations on unseen programs and test predictions under perturbation |

For every family:
1. Identify common physical/computational referent; pair at instance level.
2. Specify direction and irrecoverable information.
3. Compare against established domain algorithms (not a weak prompt-only strawman).
4. Freeze model and artifacts; validate on independent configurations.
5. Reduce and transplant; document common and domain-specific candidates.
6. Only then consider a training signal.

Avoid assuming a universal grammar across domains. The *method for discovering bridges* may be portable even when the discovered bridges are not. New modalities may demand their own encodings, calibration and inductive biases.
