# Interface layout notes

Use this reference when placing and routing USB, Ethernet, CAN, RS-485, I2C,
and crystal circuits. Numbers here are the cited vendor's guidance for the
stated context. The interface specification, the exact PHY or transceiver
datasheet, and the fabricator's stackup override them. Record vendor values as
`[TARGET]` and specification values as `[SPEC]`.

## High-speed differential interfaces (TI SoC guidance)

TI-HSI gives these rules for USB, PCIe, HDMI, SATA, and similar interfaces on
TI SoC boards [TI-HSI]. They are TI's interface-specific design rules, not a
universal spacing law; derive your own spacing from the crosstalk budget when
you deviate.

- Route high-speed signals first, over a solid GND reference. TI does not
  recommend power-plane references [TI-HSI §1.2, §2.4].
- Keep the same GND reference from source to sink. When the reference layer
  changes, add GND stitching vias within 200 mil of each signal via [TI-HSI
  §2.4].
- If a plane split is unavoidable, bridge it with stitching capacitors of 1 uF
  or less next to the crossing [TI-HSI §2.4].
- Spacing: at least 5x trace width between pairs, 30 mil to other signals, and
  50 mil to clocks or periodic signals [TI-HSI §3.1].
- No test points on high-speed pairs. Keep them away from crystals, clock
  generators, switching regulators, mounting holes, and magnetics; route at
  least 90 mil from the reference-plane edge and 1.5x trace width from plane
  voids [TI-HSI §3.2].
- Route pairs symmetrically; break out within 0.25 in of the package
  [TI-HSI §3.3].
- Through-hole receptacles: connect on the bottom layer so the pin is not a stub;
  surface-mount receptacles: connect on the top layer [TI-HSI §3.5].
- Keep via stubs below 15 mil or back-drill; enlarge anti-pads (TI cites 30 mil)
  on all layers [TI-HSI §3.6-3.8].
- ESD and EMI parts: flow-through footprints, as close to the connector as
  possible; keep unprotected traces away from protected ones; place AC-coupling
  capacitors on the protected side of the common-mode filter [TI-HSI §3.13-3.14].
- USB 2.0 differential impedance: use the value and tolerance of the USB 2.0
  specification and the PHY datasheet (`[SPEC]`); confirm the geometry with the
  fabricator's stackup.

## Ethernet PHY

TI-ETH's checklist for PHY boards [TI-ETH §2]:

- Decoupling, oscillator, and RBIAS resistor close to the PHY. A crystal drives
  only one device.
- MDI traces: under 2 in total, 100 ohm differential with +/-10 % control, length
  matched within 20 mil (1000BASE) or 50 mil (100/10BASE); minimal vias and
  stubs. Check cable impedance.
- MII traces: under 6 in, 50 ohm single-ended +/-10 %, length matched within each
  RX or TX group.
- Same-layer ground keepout at least 3x trace width, 5x preferred, around MDI and
  MII traces; at least 30 mil between differential pairs.
- Continuous ground under MDI, voided only under in-line parts (magnetics,
  chokes, AC-coupling capacitors, ESD diodes): two-layer void for standard
  designs, all layers for automotive, about 20 mil beyond the part edge.
- No metal under the magnetics on any layer unless separated by a ground plane;
  integrated-magnetics RJ45 is the exception.
- ESD diodes: TI-ETH notes that its Ethernet-specific guidance places them on
  the PHY side of the magnetics because of common-mode swings on the connector
  side, contrary to general ESD advice. Record which approach you follow.
- Earth (chassis) ground isolated from board ground by at least 20 mil on all
  layers, joined through a capacitor and a resistor of 1 Mohm or more.

## CAN and RS-485

- Place bus protection and filtering at the connector following the transceiver
  datasheet; keep the transient path aligned with the bus path.
- Keep the stub from the trunk connector to the transceiver short; the circuit
  stage derives the limit from rise time [TI-485 §6] or the CAN standard's stub
  recommendation [TI-CAN §5].
- Route bus lines as a coupled pair. Matched split-termination resistors and the
  split capacitor sit close together with a short ground connection.
- Board traces add about 0.5-0.8 pF/cm to bus loading [TI-485 §10].

## I2C

- Total bus capacitance (traces, pins, connectors, protection) sets the maximum
  pull-up value [NXP-I2C §7.1]. Keep buses short and report the estimated `Cb`
  back to the circuit stage.
- Place pull-ups once per bus segment and series resistors, if used, near the
  devices they protect.

## Crystal

- Crystal as close as possible to the MCU; short traces; no high-frequency
  traces near the oscillator [ST-XTAL §7.1].
- ST-XTAL recommends a ground guard ring and a dedicated local ground plane
  under the oscillator, connected to the nearest MCU ground; do not connect a
  metal crystal case to that oscillator ground [ST-XTAL §7.1]. Follow the MCU
  datasheet when it differs.
- Coating is recommended in humid environments, especially for low-speed
  crystals, because leakage delays or prevents start-up [ST-XTAL §7.1].
- Keep stray capacitance low and report the estimated PCB share of `Cs` to the
  circuit stage.

## Sources

- `TI-HSI`: Texas Instruments SPRAAR7J, *High-Speed Interface Layout
  Guidelines*, rev. February 2023. https://www.ti.com/lit/pdf/spraar7
- `TI-ETH`: Texas Instruments SNLA387, *Ethernet PHY PCB Design Layout
  Checklist*, June 2021. https://www.ti.com/lit/pdf/snla387
- `TI-CAN`: Texas Instruments SLOA101B, *Introduction to the Controller Area
  Network (CAN)*, rev. May 2016. https://www.ti.com/lit/pdf/sloa101
- `TI-485`: Texas Instruments SLLA272D, *The RS-485 Design Guide*, rev. May
  2021. https://www.ti.com/lit/pdf/slla272
- `NXP-I2C`: NXP UM10204, *I2C-bus specification and user manual*, Rev. 7.0,
  2021. https://www.nxp.com/docs/en/user-guide/UM10204.pdf
- `ST-XTAL`: STMicroelectronics AN2867, *Guidelines for oscillator design on
  STM8AF/AL/S and STM32 MCUs/MPUs*, Rev 25.
  https://www.st.com/resource/en/application_note/an2867-guidelines-for-oscillator-design-on-stm8afals-and-stm32-mcusmpus-stmicroelectronics.pdf
