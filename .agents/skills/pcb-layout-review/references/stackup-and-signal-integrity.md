# Stackup and signal integrity

Use this reference when choosing layer count and order, deciding whether a net
is a transmission line, choosing termination, or reviewing crosstalk, via
transitions, and controlled impedance. Vendor numbers are orientation values;
record them as `[TARGET]` with their source tag. Source tags are resolved at
the end.

## Stackup

- Microstrip needs a ground plane on an adjacent layer. Four layers (two
  signal, GND, power) are better; signals that must run as stripline need six
  layers [TI-HSL §2.2].
- Keep at least one power/ground pair on adjacent layers. A thinner dielectric
  between them lowers supply impedance and raises interplane capacitance
  [IFX-EMC §3.1.1.2; TI-HSL §2.2; ADI-MS].
- With more than four layers, route clocks and other critical nets as stripline
  between continuous planes. In IFX-EMC's simulation, a signal layer between
  GND/GND or VDD/GND gave the lowest supply noise [IFX-EMC §3.1.1.2].
- Embedding a signal layer between VDD and GND increases their spacing and
  reduces plane capacitance. Record this trade-off [IFX-EMC §3.1.1.2].
- TI-HSL §2.2 Tables 3-4 rate common 4- and 6-layer orders for decoupling, EMC,
  and signal integrity. Use them as a comparison aid; the fabricator's real
  construction decides.
- Two-layer boards make good EMC harder. Compare the board savings with the
  extra filter parts [IFX-EMC §3.1]. Distribute power by star or VDD/GND grid,
  and give every supply trace ground as its reference [IFX-EMC §3.1.1.1].

This reference does not replace the existing rule: layer count follows measured
routing, reference, interface, power, and cost evidence, never an assumption.

## Controlled impedance

- Impedance depends on width, copper thickness, dielectric height and
  permittivity, reference arrangement, solder mask, and nearby copper. Copying a
  width or gap from another board is not evidence.
- Permittivity depends on frequency. IFX-EMC's FR4 example: about 4.7 at
  1 kHz, 4.5 at 1 MHz, and 4.35 at 16 MHz [IFX-EMC §2]. Use the fabricator's
  value at the relevant frequency.
- IFX-EMC recommends non-FR4 materials above about 4 GHz [IFX-EMC §2].
- Microstrip effective permittivity depends on geometry; stripline speed
  depends only on the dielectric [TI-HSL §1.3.1].
- Closed-form microstrip/stripline formulas are plausibility checks inside
  their stated validity ranges [IFX-EMC §3.2.1]. Release geometry needs a field
  solver plus fabricator confirmation.

## Transmission-line decision

- A net needs transmission-line treatment and termination when half its
  rise/fall time is shorter than its propagation delay [IFX-EMC §1.1, §3.2.1]:
  `critical_length = rise_time / (2 * delay_per_length)`.
- Delay per length comes from the stackup. As an order of magnitude, TI-HSL's
  FR4 example gives about 5.8-5.9 ns/m for microstrip and 7.2 ns/m for
  stripline [TI-HSL §1.3.1 Table 2]. Do not reuse these values for a release.
- `scripts/si_pi_estimates.py transmission-line` computes the critical length
  and classification from a stated rise time and delay.

## Termination

Reflection coefficient: `(R - Z0) / (R + Z0)`. An open end gives +1, a short
gives -1 [TI-HSL §1.3.2]. Options [TI-HSL §1.3.2; IFX-EMC §3.2.1]:

| Method | Placement | Value | Trade-off |
|---|---|---|---|
| Series (source) | at driver | `Z0 - R_driver` | slower edge, no DC load, point-to-point |
| Parallel (load) | at receiver | `Z0` | full swing, continuous DC current |
| Thevenin | at receiver | parallel value `Z0` | DC current into both rails |
| AC | at receiver | `Z0` plus series C | no DC current, RC time constant |

IFX-EMC also uses series resistors in an orientation range of 20-200 ohms to
slow edges for lower emission. Confirm timing and optimize from IBIS/VI data or
simulation [IFX-EMC §3.2.1]. `scripts/si_pi_estimates.py` computes reflection
and series-termination values.

## Crosstalk

- Coupling is capacitive (`I = C dV/dt`) and inductive (`V = L di/dt`)
  [IFX-EMC §1.2.1].
- Forward crosstalk grows with coupled length and aggressor dV/dt; backward
  crosstalk depends on aggressor amplitude. Stripline largely cancels the
  forward component; microstrip does not [TI-HSL §1.4].
- TI-HSL and IFX-EMC cite about 2x (TI: 2-3x) trace width as a spacing rule of
  thumb [TI-HSL §1.4, §2.5; IFX-EMC §3]. Use it only as orientation; derive
  spacing and parallel length from a crosstalk budget, by simulation where it
  matters [IFX-EMC §3.2.1].
- Guard traces help mainly on two-layer boards; with a solid plane, proper
  termination is the stronger measure [IFX-EMC §1.2.1].

## Vias

- IFX-EMC cites about 0.5-1 nH per via [IFX-EMC §3.2.1]. Avoid vias on
  sensitive nets when unnecessary.
- A through via that joins two upper layers leaves an open stub. It reflects
  and can null transmission near its quarter-wave frequency. Use blind/buried
  vias or back-drilling when the data rate requires it [TI-HSL §2.5].
- Microvias (about 100 um hole) can sit in pads and cut planes less;
  blind/buried vias keep outer planes intact [IFX-EMC §2]. Treat them as
  measured cost decisions under the manufacturing gate.

## Analysis methods

IBIS models describe drivers and receivers, 2D field solvers characterize
uniform traces, 3D solvers handle vias and packages, and SPICE combines them.
Pre-layout analysis derives rules; post-layout analysis finds hot spots before
hardware [IFX-EMC §6]. KiCad's router implements geometry; it does not replace
channel simulation or measurement.

## Sources

- `IFX-EMC`: Infineon AP24026, *EMC and System-ESD Design Guidelines for Board
  Layout*, v3.5.
  https://www.infineon.com/assets/row/public/documents/30/42/infineon-ap2402635-general-pcb-applicationnotes-en.pdf
- `TI-HSL`: Texas Instruments SCAA082A, *High-Speed Layout Guidelines*, rev. A,
  2017. https://www.ti.com/lit/an/scaa082a/scaa082a.pdf
- `ADI-MS`: Analog Devices, Porley and Chesser, *What Are the Basic Guidelines
  for Layout Design of Mixed-Signal PCBs?*, Analog Dialogue 56-3, 2022.
  https://www.analog.com/en/resources/analog-dialogue/articles/what-are-the-basic-guidelines-for-layout-design-of-mixed-signal-pcbs.html
