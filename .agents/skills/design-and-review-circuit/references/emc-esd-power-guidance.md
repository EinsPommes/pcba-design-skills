# EMC, ESD, decoupling, and interface guidance for circuit review

Use this reference while auditing power, decoupling, termination, protection,
filters, oscillators, and unused pins. The exact part's datasheet and
reference design override it. Vendor numbers are orientation values; carry
them into layout constraints as `[TARGET]` with their source tag, never as
`[SPEC]`. Source tags are resolved at the end.

## Source-side choices

- Use edge rates no faster than the function requires; spectra fall at
  40 dB/decade above `1/(pi * rise_time)` [IFX-EMC §1.1; TI-HSL §1.2]. Use MCU
  slew-rate or drive-strength settings where available [IFX-EMC §3.2.1].
- A lower supply voltage lowers emission, but too low a level erodes noise
  margin [IFX-EMC §2].
- Logic with a higher input threshold (for example HC/AC families) improves
  immunity; prefer parts with low cross-conduction current [IFX-EMC §2].
- Use the lowest oscillator frequency the application allows and a PLL for
  higher internal clocks [IFX-EMC §2].
- Identify reset, interrupt, and other nets whose disturbance upsets the whole
  system, and give them filtering [IFX-EMC §3.2.1].

## Decoupling selection

- A real capacitor is a series RLC; above its self-resonant frequency it acts
  as an inductor [IFX-EMC §3.1.2.1; TI-HSL §2.4].
- Parallel values form an anti-resonance between their self-resonances.
  IFX-EMC recommends values at least a factor of 10 apart; TI-HSL shows that a
  missing decade leaves an impedance gap. Check the combined curve.
- Ceramic capacitors serve IC pins; aluminum or tantalum capacitors serve bulk
  storage at supply entries and regulators [IFX-EMC §3.1.2.1]. Check DC-bias
  derating, voltage, temperature, ESR, and ESL.
- High-value MLCCs (10-22 uF) reduce part count but were effective only up to
  about 100 MHz in IFX-EMC's measurement [IFX-EMC §3.1.2.1].
- Orientation values: IFX-EMC 10-100 nF per MCU supply pair [IFX-EMC
  §3.1.2.1]; ADI 0.01-0.1 uF at the pin plus 10-100 uF within about 25 mm
  [ADI-MS].
- Sizing method [IFX-EMC §3.1.2.1]: choose the allowed ripple `dV`; target
  impedance `Z = dV / dI`; minimum board capacitance
  `C >= 1 / (2 * pi * f_tran * Z)`, where `f_tran` is the frequency up to which
  the regulator supplies current (IFX-EMC: about 1 MHz); the maximum connection
  inductance follows from the on-chip capacitance stated by the IC vendor.
- `../pcb-layout-review/scripts/si_pi_estimates.py` is in the layout skill. If
  that skill is not installed, do the same arithmetic by hand and record the
  inputs.

## Ferrites and filters

- A ferrite bead works only together with a local capacitor on the IC side;
  without it, noise at the IC is unchanged [IFX-EMC §3.1.2.2]. Check DC
  current, voltage drop, and LC resonance.
- Choose filter topology from source and load impedance [IFX-EMC §3.2.2.2]:

| Source | Load | Topology |
|---|---|---|
| High | High | pi (C-L-C) |
| High | Low | L, inductor toward the load |
| Low | High | L, capacitor toward the load |
| Low | Low | T (L-C-L) |

- Every passive has parasitics; IFX-EMC's 1-ohm resistor example becomes
  inductive above about 30 MHz [IFX-EMC §3.2.2.1].

## Termination

Select termination per net from topology and timing [TI-HSL §1.3.2;
IFX-EMC §3.2.1]: series at the driver (`Z0 - R_driver`), parallel `Z0` at the
receiver, Thevenin, or AC (R plus C). A net needs termination when half its
rise time is shorter than its propagation delay. Record the decision and the
footprint location as a layout constraint.

## System-level ESD co-design

- HBM component ratings do not predict IEC 61000-4-2 or ISO 10605 system
  robustness [IFX-EMC §4.1].
- On-chip protection carries a few amperes for about 100-200 ns. Operating
  beyond the absolute maximum can trigger and destroy it; a snap-back clamp
  whose holding voltage lies inside the operating range can latch
  [IFX-EMC §4.2].
- If the board TVS turns on or clamps above the on-chip trigger voltage, the
  chip takes the stress. Add a series resistor between the TVS and the pin, or
  choose a lower-clamping device, and check the pulse shape [IFX-EMC §4.3].
- Decide early whether protection placement optimizes ESD (at the connector) or
  EMC filtering (at the chip) [IFX-EMC §4.4].
- High-ohmic nodes above about 100 kohm can accumulate charge across repeated
  ESD pulses and cause soft fails; give them a defined discharge path where
  the design permits [IFX-EMC §4.6].

## Unused MCU pins

IFX-EMC's guidance for its MCUs [IFX-EMC §5]; confirm with the exact device
manual:

- Dedicated inputs (NMI, READY, and similar): tie to the inactive level.
- Unused I/O: static output low in the weakest drive mode, or an input with a
  pull; leave the pad unconnected to other nets.
- Inputs without internal pull: resistor to GND (IFX-EMC: 10 kohm-1 Mohm) to
  avoid Schmitt-trigger switching on leakage after reset.

## Sources

- `IFX-EMC`: Infineon AP24026, *EMC and System-ESD Design Guidelines for Board
  Layout*, v3.5.
  https://www.infineon.com/assets/row/public/documents/30/42/infineon-ap2402635-general-pcb-applicationnotes-en.pdf
- `TI-HSL`: Texas Instruments SCAA082A, *High-Speed Layout Guidelines*, rev. A,
  2017. https://www.ti.com/lit/an/scaa082a/scaa082a.pdf
- `ADI-MS`: Analog Devices, Porley and Chesser, *What Are the Basic Guidelines
  for Layout Design of Mixed-Signal PCBs?*, Analog Dialogue 56-3, 2022.
  https://www.analog.com/en/resources/analog-dialogue/articles/what-are-the-basic-guidelines-for-layout-design-of-mixed-signal-pcbs.html
