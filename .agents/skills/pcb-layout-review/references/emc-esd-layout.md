# EMC and system-level ESD layout

Use this reference when reviewing connector entry, cables, board edges,
protection placement, or ESD return paths. Protection-device and transceiver
layout sections for the exact parts override this reference. Vendor numbers are
orientation values; record them as `[TARGET]` with their source tag.

## Mechanism first

- Name the source, coupling path, and victim [IFX-EMC §1; TI-HSL §1.1].
  Suppress at the source first.
- Coupling is conducted (shared supply/ground impedance) or radiated
  (capacitive, inductive, field). IFX-EMC places the shift from conducted to
  increasingly radiated at about 30 MHz [IFX-EMC §1.2].
- Differential-mode emission grows with signal/return loop area. Common-mode
  emission comes from cables driven by ground-system noise; lower the ground
  impedance and filter what leaves the board [IFX-EMC §1.2.1].
- Emission spectra fall at 20 dB/decade above `1/(pi * pulse_width)` and at
  40 dB/decade above `1/(pi * rise_time)` [IFX-EMC §1.1; TI-HSL §1.2]. Edge
  rate, not clock frequency, sets the high-frequency content.

## Connector entry and cables

- Do not let board noise reach cables or cable noise reach the board
  [IFX-EMC §2].
- Group connectors by function, keep analog lines away from fast lines, and
  route critical internal nets away from traces that lead to connectors
  [IFX-EMC §2, §3.2.1].
- Provide enough ground contacts for cables with critical signals; keep cables
  short and fixed; twist each signal or supply wire with its return
  [IFX-EMC §2].
- For boards with fast signals, IFX-EMC recommends a ground ring on each layer,
  stitched to the reference along the edge at no more than 5 mm pitch (closer
  for higher frequencies) [IFX-EMC §3.2.1]. Choose the pitch from the highest
  relevant frequency and confirm by measurement.

## System-level ESD

- Component HBM ratings (JEDEC JS-001) do not predict system-level robustness
  (IEC 61000-4-2, ISO 10605) [IFX-EMC §4.1].
- Shunt ESD current at the entry point (connector or bus pin) so it does not
  spread over the board. Inter-chip nets running next to ESD-stressed traces
  can still be disturbed [IFX-EMC §4.4].
- ESD favors protection at the connector; EMC filtering often favors parts at
  the chip. Decide and record which behavior the layout optimizes
  [IFX-EMC §4.4].
- ESD pulses have GHz content. Series inductance in the protection path causes
  overshoot. Use the smallest package, split a capacitor into two in parallel,
  and avoid vias or use several in parallel [IFX-EMC §4.5].
- Ground-path inductance shifts local supply-to-ground voltage. IFX-EMC's
  example (about 10 nH/cm and 10 mA/ns gives about 100 mV/cm) is enough to
  trigger undervoltage resets [IFX-EMC §4.5].
- Protection co-design (TVS versus on-chip clamps, series resistors) belongs to
  the circuit stage. The layout stage verifies that the placement and
  low-inductance paths that design assumes really exist.

## Review checks

- Entry protection sits at the connector, with a short, low-inductance path to
  the intended return.
- The transient current path does not pass through sensitive circuitry or its
  reference region.
- Board-edge stitching, if used, has a justified pitch.
- No noise path from switching nodes or clocks onto connector traces.

## Sources

- `IFX-EMC`: Infineon AP24026, *EMC and System-ESD Design Guidelines for Board
  Layout*, v3.5.
  https://www.infineon.com/assets/row/public/documents/30/42/infineon-ap2402635-general-pcb-applicationnotes-en.pdf
- `TI-HSL`: Texas Instruments SCAA082A, *High-Speed Layout Guidelines*, rev. A,
  2017. https://www.ti.com/lit/an/scaa082a/scaa082a.pdf
