# Return paths, grounding, and placement physics

Use this reference when a review touches reference planes, plane splits,
mixed-signal grounding, crystals, clock topology, or routing near sensitive
circuits. Vendor numbers below are orientation values. Record them as
`[TARGET]` with their source tag, never as `[SPEC]`, unless the exact part's
datasheet states the same requirement. Source tags are resolved at the end.

## Return current

- Every signal current returns to its source. At low frequency it follows the
  lowest resistance; at high frequency it follows the lowest loop inductance,
  directly under the trace on the adjacent reference plane [TI-HSL §1.6;
  IFX-EMC §3.2.1]. IFX-EMC uses about 1 MHz as the orientation crossover.
- Return current also uses power planes [IFX-EMC §3.1.1, §3.2.1]. A void in a
  power plane under a fast trace is a return-path defect, too.
- A slot, split, antipad chain, or reference change forces a detour. The
  larger loop raises inductance, crosstalk, and emission [TI-HSL §1.6].
- Loop inductance grows with loop area, and loops couple through shared flux
  [IFX-EMC §1.2.1]. Placement sets loop area before routing starts.

## Review checks

- Name the reference plane of every critical net and inspect it on the layer
  that actually lies adjacent in the stackup.
- No critical net crosses a split or void. TI-HSL shows a 0-ohm bridge over a
  slot as a fallback; removing the slot is better [TI-HSL §1.6].
- Every layer change of a fast net has a nearby return via (ground via next to
  the signal via, quasi-coaxial) and is checked for a changed reference height
  [TI-HSL §2.5].
- Rows of closely spaced vias in connector fields or bus fan-outs must not
  merge their antipads into a slot. Stagger or space them so return current can
  pass [TI-HSL §2.5 Fig. 15; IFX-EMC §3.1.1].
- Ground pours on signal layers are stitched to the reference with several vias
  or wide connections, or removed; poorly connected pours can resonate and
  radiate [IFX-EMC §3.1.1].

## Mixed-signal grounding

Default: one continuous ground plane, with separation achieved by placement and
routing discipline. The sources agree on the default and differ on when a split
is justified. Present both positions with their conditions; do not pick one
silently.

- ADI-MS: a single solid plane is best for one ADC/DAC with low digital
  current; a split AGND/DGND joined at one star point is an option for complex
  systems with several high-current mixed-signal devices. Device datasheet
  grounding guidance has priority.
- TI-HSL §2.3: prefer a continuous plane; split planes act as slot antennas and
  force detours for crossing signals.
- IFX-EMC §3.1.1: high-frequency signals need a homogeneous ground reference;
  separating grounds is possible only in low-speed systems.

A deliberate split passes review only when all of these hold
[TI-HSL §2.3; ADI-MS]:

- The grounds join at exactly one point, near the converter or supply entry.
- No signal crosses the gap except over the bridge.
- Each subsystem's return current reaches the common point without passing
  through the other subsystem.
- Each power plane overlaps only its own ground plane, and no bypass capacitor
  connects a supply to an unrelated ground.
- The separation exists on all layers, the star connection is wide, and the
  plane has no narrow necks.

## Placement guidance

- Floor-plan along the schematic signal path before placing parts [ADI-MS].
- I/O connectors on one edge, grouped by function, away from high-speed
  circuits; keep high-speed traces off the board edge [IFX-EMC §2, §3,
  §3.2.1].
- Crystals, oscillators, and clock generators next to the device they clock,
  away from I/O connectors and board edges [IFX-EMC §3].
- High-current loads close to the regulator output; a footprint for a series
  termination resistor next to each fast driver [IFX-EMC §3].
- Route critical nets manually, not with the autorouter [IFX-EMC §3].

## Crystal oscillator

- Load capacitors sit between the MCU oscillator pins and the crystal; the loop
  stays short [IFX-EMC §3.1.1].
- IFX-EMC recommends a local ground island for the oscillator loop (crystal,
  load capacitors, VSSosc) that touches global ground at one point on the side
  opposite the VSSosc pin. The MCU datasheet's oscillator layout overrides this.
- With an asymmetric stackup, IFX-EMC suggests the crystal on the side farthest
  from the reference ground layer [IFX-EMC §3].

## Clock topology

- Avoid branched clock nets; branches reflect and skew arrivals [TI-HSL §2.6].
- Use a terminated daisy chain (check accumulated delay), point-to-point
  outputs from a clock driver, or a driver tree with delay compensation.
- Derive length matching from the timing budget, not visual symmetry.

## Routing practice

- 45-degree or rounded corners on controlled-impedance or fast-edge traces are
  low-cost good practice [TI-HSL §2.5; IFX-EMC §3.2.1]; they do not replace
  impedance control.
- Route adjacent signal layers orthogonally [TI-HSL §2.5; IFX-EMC §3.2.1].
- Keep sensitive traces from running parallel to fast or noisy traces; if
  unavoidable, keep the parallel run short [IFX-EMC §2].
- Filter reset and interrupt inputs; disturbance there upsets the whole system
  [IFX-EMC §3.2.1].
- Avoid vias in differential pairs; if unavoidable, place them symmetrically in
  both conductors [TI-HSL §2.5].

## Sources

- `IFX-EMC`: Infineon AP24026, *EMC and System-ESD Design Guidelines for Board
  Layout*, v3.5.
  https://www.infineon.com/assets/row/public/documents/30/42/infineon-ap2402635-general-pcb-applicationnotes-en.pdf
- `TI-HSL`: Texas Instruments SCAA082A, *High-Speed Layout Guidelines*, rev. A,
  2017. https://www.ti.com/lit/an/scaa082a/scaa082a.pdf
- `ADI-MS`: Analog Devices, Porley and Chesser, *What Are the Basic Guidelines
  for Layout Design of Mixed-Signal PCBs?*, Analog Dialogue 56-3, 2022.
  https://www.analog.com/en/resources/analog-dialogue/articles/what-are-the-basic-guidelines-for-layout-design-of-mixed-signal-pcbs.html
