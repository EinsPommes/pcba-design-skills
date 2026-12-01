# Switching regulator layout

Use this reference for any inductive switching converter (buck, boost,
flyback, inverting buck-boost, SEPIC) [TI-1149]. The controller datasheet's
layout section and the vendor's evaluation board override it. Vendor numbers
are orientation values; record them as `[TARGET]`.

## Find the critical paths first

- Draw the current paths for the switch-on and switch-off states. The traces
  whose current changes abruptly between the two states are the critical
  "AC" paths; traces in series with the main inductor carry smooth "DC" current
  and are not critical [TI-1229 §3].
- For a buck, the critical loop runs from the input bypass capacitor through the
  switch and the catch diode or synchronous FET. For a boost, the pulsed loop is
  on the output side. Repeat the analysis for every topology [TI-1229 §3, §4].
- Trace inductance, not resistance, causes the problem: `V = L di/dt`. TI-1229
  cites about 20 nH per inch of trace; 1 A switched in 30 ns over one inch
  already induces about 0.7 V [TI-1229 §3].
- The IC ground pin carries fast gate-drive and logic current spikes, so its
  connection is critical even in a buck [TI-1229 §3].

## Placement order

1. Input high-frequency bypass capacitor next to the VIN and GND pins, on the
   same layer as the IC, connected without vias [TI-1229 §4, §5; TI-1149 §3].
   TI-1229 uses 0.1-0.47 uF ceramic as its example; the bulk capacitor may sit
   slightly farther away once the bypass capacitor carries the edge.
2. Catch diode or synchronous FET next to the SW and GND pins with short, fairly
   wide traces and no vias [TI-1229 §4].
3. Inductor, output capacitors, and output diode close together [TI-1149 §5].
4. Arrange the components so the switching current loops of both states circulate
   in the same direction [TI-1149 §5].
5. Feed-forward and compensation parts close to the IC and away from the
   inductor [TI-1149 §3, §4].

The remaining parts are less critical once the two loops are right
[TI-1229 §4]. A snubber is a repair for a bad layout, not a design tool
[TI-1229 §4].

## Switch node

- Keep switch-node copper as small as the current allows. It is a high dV/dt
  antenna and couples capacitively into planes and nearby traces [TI-1229 §5].
- Widening a trace reduces inductance only logarithmically; shorten first
  [TI-1229 §5].
- Do not copy the switch node onto the opposite layer as a thermal island if it
  breaks the ground plane [TI-1229 §5].
- When the diode tab is the switch node (buck), a large heatsink area conflicts
  with EMI. Consider anode-tab parts or electrically isolated heatsinking
  [TI-1229 §6.3].

## Feedback and sensing

- The feedback node is high impedance and the only critical signal trace. Keep
  it away from the inductor, switch node, and diode; do not run it under them or
  in parallel with power traces [TI-1149 §2; TI-1229 §8].
- Place the divider near the IC so the long trace carries low-impedance output
  voltage and the high-impedance node stays short [TI-1229 §8].
- Run the divider's top and bottom connections close together. Sense the output
  where regulation is required, using a Kelvin connection separate from the
  load current path where the controller supports remote sensing.
- Route feedback on the layer opposite the inductor with a ground plane in
  between when possible [TI-1149 §2].

## Ground

- Connect the grounds of the IC, input capacitors, output capacitors, and diode
  close together and directly to a ground plane [TI-1149 §5].
- Keep the ground plane continuous; a plane does not replace correct placement
  of the two critical components [TI-1229 §7].
- On multilayer boards, a ground plane can separate the power layer from the
  signal layer [TI-1149 §5]. Higher-power designs may use separate power and
  signal grounds joined at one defined point [TI-1229 §7]; follow the controller
  datasheet for where that point is.

## Vias and thermal design

- Avoid vias in critical loops. If unavoidable, use several in parallel
  [TI-1229 §5].
- Thermal vias under a power tab work best when small enough to fill during
  plating; TI-1229 cites 0.3-0.33 mm barrel diameter at 1-1.2 mm pitch and warns
  about solder wicking with larger holes [TI-1229 §6.3]. Agree via fill or tenting
  with the manufacturer.
- Copper area for cooling has diminishing returns. Size it from the actual
  dissipation, using the average current, not the load current [TI-1229 §6.3].
  The device datasheet's thermal data takes precedence [TI-1149 §6].
- Use closed-core or shielded inductors; orient open cores away from sensitive
  circuits [TI-1149 §1].

## Review checks

- Critical loops identified for every converter state and drawn in the review.
- Bypass capacitor and diode/FET placement meet the datasheet layout, without vias.
- Switch-node area minimal; no ground-plane break for thermal islands.
- Feedback divider at the IC, feedback trace clear of noise sources.
- Converter evidence (efficiency, ripple, switch-node ringing) is a
  bring-up measurement, not a layout claim.

## Sources

- `TI-1149`: Texas Instruments SNVA021C, *AN-1149 Layout Guidelines for
  Switching Power Supplies*, rev. April 2013. https://www.ti.com/lit/pdf/snva021
- `TI-1229`: Texas Instruments SNVA054C, *AN-1229 SIMPLE SWITCHER PCB Layout
  Guidelines*, rev. April 2013. https://www.ti.com/lit/pdf/snva054
