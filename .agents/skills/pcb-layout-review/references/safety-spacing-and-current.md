# Safety spacing and current capacity in layout

Use this reference when implementing insulation barriers, high-voltage nets,
or high-current paths. Required safety distances come from the circuit stage as
`[SPEC]` values with a standard and table reference. If they are missing for a
hazardous-voltage barrier, the layout gate is `BLOCKED`; do not choose a
distance in layout.

## Implementing insulation barriers

- Model each barrier as a net-class pair with a custom rule. Keep clearance
  (air) and creepage (surface) separate: they come from different tables and
  can differ [TI-CC].
- KiCad 9.0 provides a `creepage` constraint and a *Creepage violation* DRC
  check in addition to `clearance` [KICAD-PCB]. Use both, and verify the
  creepage result visually across pads, component bodies, and slots; check the
  version's limitations in its documentation.
- The distance applies on every layer and between every conductive part,
  including pads, vias, zone fills, copper under component bodies, mounting
  hardware, and shield cans. A component body that bridges the barrier must have
  its own rated creepage; TI-CC notes that the shortest path can run across the
  side of a package.
- Inner layers are a solid-insulation question, not an air or surface
  question. IPC-2221 inner-layer spacing is functional only [TI-CC]. Safety
  insulation through laminate needs the standard's solid-insulation rules.
- Slots increase creepage but not clearance and need the standard's minimum
  width for the pollution degree [TI-CC]. Route the slot in Edge.Cuts or as
  documented milling, and check edge clearance.
- Conformal coating that the design relies on is a manufacturing requirement.
  Record it in the release package [TI-CC].
- The barrier keepout must survive copper pours. Use a rule area or
  `disallow` constraint, not only a net-class clearance.

## Functional spacing (non-safety)

KiCad's PCB Calculator *Electrical Spacing* tool shows IPC-2221 minimum spacing
by voltage (DC or AC peak) with columns B1 internal conductors, B2 external
uncoated below 3050 m, B3 external uncoated above 3050 m, B4 external with
permanent polymer coating, A5 external with conformal coating over assembly,
A6 external component lead uncoated, and A7 external component lead coated
[KICAD-CALC]. Use the larger of the functional and safety values.

## Current capacity

Current capacity depends on an allowed temperature rise, not on a fixed width
per amp [TI-1229 §6.1].

- KiCad's *Track Width* tool uses the IPC-2221 relation
  `I = k * dT^0.44 * (W * H)^0.725`, with I in A, dT in degC, W and H in mils,
  k = 0.048 for external and 0.024 for internal traces [KICAD-CALC].
- KiCad states validity limits: up to 35 A external or 17.5 A internal, up to
  100 degC rise, and up to 400 mil (10 mm) width [KICAD-CALC]. Outside them the
  result is not evidence.
- IPC-2221 is known to be conservative for many cases; IPC-2152 is the newer
  method and is not in KiCad's calculator. Name the method used.
- `scripts/si_pi_estimates.py trace-width` computes the IPC-2221 width and
  flags inputs outside KiCad's stated validity range.
- Size switching-converter traces from the average current in each section:
  for a buck, about `Iout * D` on the input side and `Iout * (1 - D)` on the
  output side [TI-1229 §6.1].
- Temperature rise adds to ambient and to heat from neighboring parts; TI
  suggests keeping FR4 below 120 degC [TI-1229 §6.1].
- Plating on vias and outer layers changes finished copper thickness; confirm
  the finished thickness with the manufacturer before relying on the
  calculation [TI-1229 §6.1].
- AN-1149 gives "one standard via per 200 mA" as a practice for current between
  planes [TI-1149 §5]. Treat it as an orientation value, and check via current
  with the manufacturer's plating thickness.

Record each high-current path with current, method, allowed rise, copper
thickness, resulting width, and via count as `[TARGET]` until it is measured.

## Sources

- `TI-CC`: Texas Instruments SLUP419, *Demystifying Clearance and Creepage
  Distance for High-Voltage End Equipment*, 2024.
  https://www.ti.com/lit/pdf/slup419
- `TI-1229`: Texas Instruments SNVA054C, *AN-1229 SIMPLE SWITCHER PCB Layout
  Guidelines*, rev. April 2013. https://www.ti.com/lit/pdf/snva054
- `TI-1149`: Texas Instruments SNVA021C, *AN-1149 Layout Guidelines for
  Switching Power Supplies*, rev. April 2013. https://www.ti.com/lit/pdf/snva021
- `KICAD-CALC`: KiCad 9.0 PCB Calculator manual, Track Width and Electrical
  Spacing tools. https://docs.kicad.org/9.0/en/pcb_calculator/pcb_calculator.html
- `KICAD-PCB`: KiCad 9.0 PCB Editor manual, custom rules and DRC checks.
  https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html
