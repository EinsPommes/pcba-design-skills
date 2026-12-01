# Insulation coordination: clearance and creepage requirements

Use this reference when a design touches mains, any voltage above extra-low
voltage, isolated supplies, isolated interfaces, or user-accessible parts. The
circuit stage determines the required distances; the layout stage only
implements them. Required distances come from the applicable standard's
tables. Record them as `[SPEC]` with standard, edition, and table number. This
reference explains the method; it is not a substitute for the standard.

Stop with `BLOCKED` when the end-equipment standard, insulation grade, or any
input parameter below is unknown for a hazardous-voltage design. Never invent a
distance, and never derive a safety distance from an IPC functional-spacing
table alone.

## Terms

- Clearance: shortest distance through air between two conductive parts. It
  must withstand transient overvoltages. It depends on the impulse voltage,
  pollution degree, and altitude (air pressure) [TI-CC; TI-IEC60664 §1.1].
- Creepage: shortest distance along the surface of solid insulation. It must
  withstand the long-term working voltage (RMS). It depends on working voltage,
  pollution degree, and material group (CTI) [TI-CC; TI-IEC60664 §1.1].
- Creepage can never be smaller than clearance [TI-CC].
- Insulation grades [TI-CC; TI-IEC60664 §1.2]:
  - functional: needed only for correct operation; no shock protection;
  - basic: single level of protection against electric shock;
  - supplementary: additional independent layer for single-fault protection;
  - double: basic plus supplementary;
  - reinforced: one insulation system equivalent to double insulation.

## Input parameters

| Parameter | Determines | Source of the value |
|---|---|---|
| End-equipment standard | which tables apply | product scope (see below) |
| Insulation grade per barrier | basic/reinforced/functional | standard's isolation rules, earthing |
| Mains nominal voltage and overvoltage category | rated impulse voltage | installation location |
| Working voltage (RMS and peak) | creepage | worst-case operation, measured or simulated |
| Pollution degree | clearance and creepage | micro-environment, coating, enclosure |
| Material group (CTI) | creepage | laminate and component datasheets |
| Altitude | clearance correction | product specification |

Pollution degrees [TI-CC; TI-IEC60664 §1.5]: PD1 sealed or coated with dry,
non-conductive pollution; PD2 occasional condensation, typical for labs,
offices, and equipment enclosures; PD3 conductive or condensing pollution, for
example industrial machinery; PD4 persistent conductivity, outdoor.

Overvoltage categories [TI-CC]: I protected circuits behind measures that limit
transients; II equipment plugged into a fixed installation; III part of the
fixed installation; IV origin of the installation.

Material groups by CTI [TI-CC]: I (CTI at least 600), II (400 to below 600),
IIIa (175 to below 400), IIIb (100 to below 175). TI states that most FR4 is
rated IIIa. Check the laminate datasheet; components (isolators, optocouplers)
can have a different group from the board.

## Procedure

1. Identify the end-equipment standard. TI-CC names IEC 60664-1 as the
   foundation and lists IEC 62368-1 (audio/video, IT, telecom), IEC 61800-5-1
   (motor drives), and IEC 62109-1 (solar) as product standards that build on
   it. Use the product standard when one applies.
2. Split the circuit into voltage blocks without internal galvanic isolation
   and decide the insulation grade for every block pair [TI-IEC60664 §2.2].
   Earthing a circuit often lowers the grade required [TI-CC].
3. Determine the working voltage of every barrier: RMS for creepage, peak for
   clearance, including normal repetitive transients [TI-IEC60664 §2.2].
4. Clearance: obtain the rated impulse voltage from the mains voltage and
   overvoltage category, then the clearance from the standard's clearance
   table. For reinforced insulation where the table lists basic values only, use
   the next higher impulse voltage step. Above 2000 m, apply the altitude
   correction factor from the standard [TI-CC; TI-IEC60664 §2.2].
5. Creepage: obtain the distance from the standard's creepage table using
   working voltage, pollution degree, and material group. For reinforced
   insulation, double the basic value [TI-CC; TI-IEC60664 §2.2]. Use the worst
   material group of every insulating surface in the path.
6. The insulation distance to implement is the larger of the clearance and
   creepage results [TI-IEC60664 §2.2]. Some product standards add further
   rules; TI-IEC60664 notes that IEC 61800-5-1 raises creepage to the clearance
   when it is smaller.
7. Record every input, table reference, and result in the circuit review as
   `[SPEC]`, and hand each barrier to layout as a named net-class pair with its
   distance and the surface/air distinction.

TI-CC's own worked example (telecom AC/DC, 400 V working, PD2, reinforced,
5000 m) reaches 4 mm creepage for material group I and 8 mm for group III, and
5.33 mm clearance after a 1.48 altitude factor. It is an illustration of the
method, not a value to reuse.

## When the distance cannot be met

- Coating can lower the pollution degree or allow coated-board tables; it then
  becomes a controlled manufacturing requirement [TI-CC].
- A slot in the board increases creepage but not clearance. The slot must meet
  the minimum width the standard gives for the pollution degree [TI-CC].
- For functional insulation only, a production high-potential test can be used
  when distances cannot be met; TI-CC cites the test voltage as roughly twice
  the working voltage plus 1000 V and lists the governing standard sections.
  This never replaces safety insulation.

## Functional spacing is a separate question

IPC-2221 conductor spacing (internal layers, external uncoated or coated,
component leads) addresses functional operation, not user safety [TI-CC]. Use
it for non-safety voltage differences, and use the larger of the safety and
functional value where both apply. KiCad's PCB Calculator shows the IPC-2221
minimum spacing table [KICAD-CALC].

## Sources

- `TI-CC`: Texas Instruments SLUP419, Zhang and LaBella, *Demystifying
  Clearance and Creepage Distance for High-Voltage End Equipment*, Power Supply
  Design Seminar 2024. https://www.ti.com/lit/pdf/slup419
- `TI-IEC60664`: Texas Instruments SLUAAR5, *Circuit Board Insulation Design
  According to IEC60664 for Motor Drive Application*, August 2023.
  https://www.ti.com/lit/pdf/sluaar5
- `KICAD-CALC`: KiCad 9.0 PCB Calculator manual, Electrical Spacing tool.
  https://docs.kicad.org/9.0/en/pcb_calculator/pcb_calculator.html
- Governing standards (purchase required): IEC 60664-1, IEC 62368-1,
  IEC 61800-5-1, IEC 62109-1, IEC 61010-1, IPC-2221B.
