# LAB-01 research corpus inventory

Snapshot date: 2026-12-07. Source revisions are fixed for the initial experimental corpus. No upstream repository was changed.

| Repository | Main snapshot | Role |
| --- | --- | --- |
| [orbitfabric-reference-mission](https://github.com/OrbitFabric/orbitfabric-reference-mission/tree/630a1438f2a52d173a00a8745750d1bb1b8df3fb) | `630a1438f2a52d173a00a8745750d1bb1b8df3fb` | Reference Mission and R1/R2/R3 |
| [orbitfabric](https://github.com/OrbitFabric/orbitfabric/tree/5196e128974510b4cbd3bcd89ea971ff2b68301b) | `5196e128974510b4cbd3bcd89ea971ff2b68301b` | Core examples and future conformance cases |
| [orbitfabric-openobsw-opensvf-adapter](https://github.com/OrbitFabric/orbitfabric-openobsw-opensvf-adapter/tree/d6d9cdac7c8e9f37fee8336668b4c49b50e45151) | `d6d9cdac7c8e9f37fee8336668b4c49b50e45151` | Adapter ping projection and future runtime cases |
| [orbitfabric-openc3-cosmos-adapter](https://github.com/OrbitFabric/orbitfabric-openc3-cosmos-adapter/tree/abf7f2b305d9cda0d97d4c09535ba7ce93ac375e) | `abf7f2b305d9cda0d97d4c09535ba7ce93ac375e` | Adapter verification example |
| [orbitfabric-fprime-adapter](https://github.com/OrbitFabric/orbitfabric-fprime-adapter/tree/67b7fce285490f4834e8524785ae7e63b3dea51a) | `67b7fce285490f4834e8524785ae7e63b3dea51a` | Adapter contract evolution example |
| [orbitfabric-eds-cfs-adapter](https://github.com/OrbitFabric/orbitfabric-eds-cfs-adapter/tree/5021b80244df065e4773cfeca509905c6d253850) | `5021b80244df065e4773cfeca509905c6d253850` | Native cFS interface example |
| [spacecraft-recovery-evidence-poc](https://github.com/OrbitFabric/spacecraft-recovery-evidence-poc/tree/5b56b1c99a623ac49966d93ccee8a7e5edff2a9f) | `5b56b1c99a623ac49966d93ccee8a7e5edff2a9f` | Reserved G0 recovery research |
| [OrbitFabric-Architecture-Lab](https://github.com/OrbitFabric/OrbitFabric-Architecture-Lab/tree/2b5cf485b5004697348437bff521996e543783bb) | `2b5cf485b5004697348437bff521996e543783bb` | Governing architecture only |

## Selected files

- [stop](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/scenarios/payload_stop_acquisition_verification.yaml): Stop command and declared outcomes. Split: development; authority: scenario_declaration.
- [low](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/scenarios/eclipse_low_power_payload_suspension.yaml): Low power and expected automatic dispatch. Split: development; authority: scenario_declaration.
- [fault](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/mission/faults.yaml): Fault predicates and recovery. Split: development; authority: mission_declaration.
- [rules](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/mission/commandability.yaml): Commandability and autonomy. Split: development; authority: mission_declaration.
- [backlog](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/scenarios/delayed_sband_downlink_backlog_pending.yaml): Data flow declaration and pending histogram. Split: development; authority: scenario_declaration.
- [r1](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/engineering-stories/01-one-contract-flight-ground/reference-project/README.md): Flight/ground projection and runtime proof documentation. Split: development; authority: project_documentation.
- [r2](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/engineering-stories/02-one-intent-two-executions/reference-project/README.md): Synthetic assessments and physical execution NOT RUN. Split: development; authority: project_documentation.
- [r2_accounting](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/engineering-stories/02-one-intent-two-executions/reference-project/artifacts/g1/scenario_projection_accounting.json): Projected versus not_projected atoms. Split: development; authority: retained_projection_record.
- [demo](https://github.com/OrbitFabric/orbitfabric/blob/5196e128974510b4cbd3bcd89ea971ff2b68301b/examples/demo-3u/scenarios/battery_low_during_payload.yaml): Synthetic low voltage scenario. Split: development; authority: scenario_declaration.
- [cosmos](https://github.com/OrbitFabric/orbitfabric-openc3-cosmos-adapter/blob/abf7f2b305d9cda0d97d4c09535ba7ce93ac375e/examples/01-scenario-verification-projection/scenario.yaml): Stop acquisition example. Split: development; authority: scenario_declaration.
- [fprime](https://github.com/OrbitFabric/orbitfabric-fprime-adapter/blob/67b7fce285490f4834e8524785ae7e63b3dea51a/examples/reference-contract-evolution/README.md): Stable identities across two native layouts. Split: development; authority: project_documentation.
- [r3](https://github.com/OrbitFabric/orbitfabric-reference-mission/blob/630a1438f2a52d173a00a8745750d1bb1b8df3fb/engineering-stories/03-standards-backed-path-to-cfs/reference-project/README.md): Historical positive and negative native proof index. Split: validation; authority: project_documentation.
- [eds](https://github.com/OrbitFabric/orbitfabric-eds-cfs-adapter/blob/5021b80244df065e4773cfeca509905c6d253850/examples/cfs/of_demo_app/README.md): Generated interface, mission topic allocation, fixed application. Split: validation; authority: project_documentation.
- [ping](https://github.com/OrbitFabric/orbitfabric-openobsw-opensvf-adapter/blob/d6d9cdac7c8e9f37fee8336668b4c49b50e45151/examples/reference/scenarios/ping-verification.yaml): Command and Core-side expected outcomes. Split: held_out; authority: scenario_declaration.
- [ping_projection](https://github.com/OrbitFabric/orbitfabric-openobsw-opensvf-adapter/blob/d6d9cdac7c8e9f37fee8336668b4c49b50e45151/examples/02-scenario-verification-projection/README.md): Profile obligations versus Core expectations. Split: held_out; authority: project_documentation.
- [finch](https://github.com/OrbitFabric/orbitfabric/blob/5196e128974510b4cbd3bcd89ea971ff2b68301b/examples/finch-inspired-minislice/scenarios/image_acquisition_downlink_constraint.yaml): Image acquisition, compression and constrained contact. Split: held_out; authority: scenario_declaration.
- [safe](https://github.com/OrbitFabric/spacecraft-recovery-evidence-poc/blob/5b56b1c99a623ac49966d93ccee8a7e5edff2a9f/README.md): G0 accepted; G1 review candidate; no final A/B/C assessment claimed. Split: reserved; authority: project_documentation.

## Further expansion

Core conformance fixtures, the OreSat-inspired minislice, additional Reference Mission scenarios, adapter native artifacts and the later SAFE Is Not Ready G1 candidate are not ingested in v0.1. R3 and adapter EDS documentation are grouped by proof lineage despite living in different repositories. Do not mix candidate G1 evidence into accepted G0. Reconcile source availability, licenses and exact identities before expanding.

No native execution or Core export has been performed for LAB-01. The inventory is a bounded discovery, not an exhaustive audit. Dataset verification is structural and source-informed; independent expert labels and source-level feature extraction remain pending.
