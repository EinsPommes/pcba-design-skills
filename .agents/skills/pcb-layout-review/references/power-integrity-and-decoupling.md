# Power integrity and decoupling layout

Use this reference when reviewing supply routing, planes, decoupling placement
and mounting, ferrite beads, or plane resonance. The exact IC datasheet and
reference layout override everything here. Vendor numbers are orientation
values; record them as `[TARGET]` with their source tag.

## Supply structure

- Route each supply together with its return, along the same path. Separate
  supply and return routes create potential differences and common-mode
  problems [IFX-EMC §3.1.1].
- Lead supply and ground directly from the entry to each functional unit;
  keep power routing short, direct, and wide [IFX-EMC §3.1.1; ADI-MS].
- Where devices have separate analog and digital supply pins, keep the supply
  systems separate and filter at the regulator output [IFX-EMC §3.1; ADI-MS].
- A segmented VDD plane gives each functional unit its own area; areas of the
  same supply join at a star point near the regulator or connector
  [IFX-EMC §3.1.1].
- Power planes of different domains must not overlap; noise couples through
  the interplane capacitance [IFX-EMC §3.2.1; TI-HSL §2.3].

## Plane resonance and edges

- A power/ground plane pair resonates. If a harmonic of an operating frequency
  hits a resonance, emission rises sharply; smaller planes resonate higher
  [IFX-EMC §3.1.1].
- IFX-EMC's options: size planes so resonances fall outside critical bands;
  distribute VDD by traces from a star point with locally decoupled "power
  islands" under each MCU or logic device; or, in some high-speed designs, use
  the plane capacitance as calculated distributed decoupling.
- IFX-EMC recommends pulling the VCC plane back from the board edge by 20 times
  the dielectric height to the adjacent plane ("20H") [IFX-EMC §3]. Its benefit
  depends on the stackup; record it as a vendor recommendation to validate.

## Decoupling placement and mounting

- The smallest-value capacitor sits closest to the supply pin. Supply current
  flows from the plane through the capacitor pad into the pin, so the capacitor
  is in the current path rather than beside it [TI-HSL §2.4; IFX-EMC
  §3.1.2.1].
- Contact the capacitor first, then via to the planes. Place vias on the outer
  side of the capacitor or directly on or in the pads. Two parallel vias lower
  inductance further; in IFX-EMC's comparison, vias directly on the pads gave
  the lowest impedance [IFX-EMC §3.1.2.1].
- Keep the GND and VDD vias of one capacitor close together. Prefer the IC's
  board side; on the opposite side use two or more vias or microvias
  [IFX-EMC §3.1.2.1].
- BGA packages with central VSS and VDD on the inner ring decouple well from the
  opposite side [IFX-EMC §2].
- On a multilayer board, a via connection to the planes beat a trace connection
  above about 400 MHz in IFX-EMC's comparison [IFX-EMC §3.1.1.2].
- ADI's orientation: 0.01-0.1 uF as close as physically possible, 10-100 uF
  within about 25 mm (one inch) [ADI-MS].

Pin versus global decoupling [IFX-EMC §3.1.2.1]:

- Pin decoupling: each VDD/GND pair first meets its capacitor, then the
  planes. Best per-pin behavior, highest part count.
- Global decoupling: pins go straight to the planes and capacitors are spread
  around the device. Fewer parts, larger loops; IFX-EMC recommends at least half
  as many capacitors as supply pairs. Not available on a two-layer board without
  planes.

## Ferrite beads

A ferrite bead isolates the regulator side from IC noise only together with a
local capacitor on the IC side. Without that capacitor, noise at the IC is
unchanged [IFX-EMC §3.1.2.2]. Check DC current, voltage drop, and LC
resonance. Add a bead because a coupling path requires it, not by habit.

## Review checks

- Every IC supply pin has local decoupling in its current path, mounted as
  above, with the via count and side recorded.
- Combined capacitor impedance was checked for anti-resonance (see the circuit
  stage's values; adjacent values at least a decade apart per IFX-EMC).
- No unrelated-domain plane overlap; plane resonance considered for fast
  boards.
- Ferrites have a local capacitor and a checked DC drop.

## Sources

- `IFX-EMC`: Infineon AP24026, *EMC and System-ESD Design Guidelines for Board
  Layout*, v3.5.
  https://www.infineon.com/assets/row/public/documents/30/42/infineon-ap2402635-general-pcb-applicationnotes-en.pdf
- `TI-HSL`: Texas Instruments SCAA082A, *High-Speed Layout Guidelines*, rev. A,
  2017. https://www.ti.com/lit/an/scaa082a/scaa082a.pdf
- `ADI-MS`: Analog Devices, Porley and Chesser, *What Are the Basic Guidelines
  for Layout Design of Mixed-Signal PCBs?*, Analog Dialogue 56-3, 2022.
  https://www.analog.com/en/resources/analog-dialogue/articles/what-are-the-basic-guidelines-for-layout-design-of-mixed-signal-pcbs.html
