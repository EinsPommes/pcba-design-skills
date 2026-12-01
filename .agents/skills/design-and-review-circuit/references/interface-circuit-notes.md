# Interface circuit notes

Use this reference to check termination, biasing, loading, and protection of
common interfaces. The interface specification and the exact transceiver
datasheet override it. Carry layout-relevant results to the layout stage as
`[SPEC]` when they come from the specification or datasheet, otherwise as
`[TARGET]`.

## CAN (ISO 11898 high-speed)

- TI-CAN summarizes ISO 11898 as up to 1 Mbps over 40 m with up to 30 nodes,
  a recommended maximum unterminated stub of 0.3 m, and twisted-pair cable of
  120 ohm characteristic impedance [TI-CAN §5].
- Terminate both cable ends with 120 ohm. Do not place the termination on a node
  that can be unplugged, or the bus loses termination [TI-CAN §5].
- Split termination (two matched 60 ohm resistors with a capacitor to ground)
  filters common-mode noise; TI-CAN gives 4.7 nF as a typical high-speed value
  and stresses matched resistors [TI-CAN §5.1.13]. Recalculate for the bit rate.
- After assembly the main bus-pin threat is surge rather than handling ESD
  [TI-CAN §5.1.2]. Check common-mode range, bus-fault protection, and
  unpowered-node behavior against the application [TI-CAN §5.1].
- CAN FD and the exact transceiver add their own requirements; use the
  transceiver datasheet's layout and protection section.

## RS-485

- RS-485 networks are daisy chains with short stubs; terminate both trunk ends
  with resistors matching the cable impedance, commonly 120 ohm [TI-485 §6].
- Split termination (two matched 60 ohm resistors) adds common-mode filtering;
  mismatched tolerances convert common-mode noise into differential noise
  [TI-485 §6].
- Stub length: the stub's electrical length should be below one tenth of the
  driver rise time: `L_stub <= t_r * v * c / 10` [TI-485 §6]. Slower drivers
  allow longer stubs.
- Failsafe: built-in failsafe gives only small noise margin; for noisy
  environments add external bias resistors. TI-485's worked example (minimum
  bus supply 4.75 V, 0.25 V differential bias, 120 ohm) yields about 528 ohm,
  built as 523 ohm resistors [TI-485 §7]. Recalculate for the actual supply and threshold.
- Loading: the standard allows 32 unit loads; failsafe biasing can consume up to
  20 unit loads of that budget [TI-485 §8].
- Data rate versus length: TI-485 quotes the conservative rule
  `length[m] * rate[bps] < 10^7` [TI-485 §9].
- Ground potential differences between remote nodes add common-mode voltage.
  Direct ground wires create loops; galvanic isolation of signal and supply is
  the robust solution for long links [TI-485 §11].

## I2C

- Pull-up resistor range [NXP-I2C §7.1]:
  - `Rp_max = t_r / (0.8473 * Cb)`, with `t_r` the maximum rise time of the
    mode and `Cb` the total bus capacitance;
  - `Rp_min = (VDD - VOL_max) / IOL`.
- Mode limits from NXP-I2C Table 10 and the static characteristics:
  Standard-mode `t_r` max 1000 ns, Fast-mode 300 ns, Fast-mode Plus 120 ns;
  `Cb` max 400 pF (Standard/Fast) and 550 pF (Fast-mode Plus); `VOL` max
  0.4 V at 3 mA (Standard/Fast) and 20 mA (Fast-mode Plus).
- Optional series resistors protect the I/O stages and reduce ringing; account
  for them in timing [NXP-I2C].
- `../pcb-layout-review/scripts/si_pi_estimates.py i2c-pullup` computes the
  range when the layout skill is installed; otherwise do the arithmetic by hand
  and record the inputs.

## Crystal oscillator (Pierce)

- Load capacitance seen by the crystal: `CL = (CL1 * CL2) / (CL1 + CL2) + Cs`,
  where `Cs` is the pin plus PCB stray capacitance; CL must match the crystal's
  specified load [ST-XTAL §3.3].
- Start-up margin: when the MCU datasheet specifies `gm`, require
  `gm / gmcrit > 5`; when it specifies a maximum critical transconductance,
  check that limit instead [ST-XTAL §3.4].
- Check drive level against the crystal rating; an external resistor may be
  needed [ST-XTAL §3.5].
- `../pcb-layout-review/scripts/si_pi_estimates.py crystal-load` computes the
  external capacitor value for symmetric `CL1 = CL2`.

## USB 2.0 and Ethernet

- USB and Ethernet impedance, protection, and magnetics placement are layout
  constraints; see the layout skill's interface notes. In the circuit review,
  confirm connector pinout, ESD device working voltage relative to the signal
  levels, common-mode filter options, and where Ethernet ESD protection sits
  relative to the magnetics [TI-ETH].

## Sources

- `TI-CAN`: Texas Instruments SLOA101B, Corrigan, *Introduction to the
  Controller Area Network (CAN)*, rev. May 2016. https://www.ti.com/lit/pdf/sloa101
- `TI-485`: Texas Instruments SLLA272D, Kugelstadt, *The RS-485 Design Guide*,
  rev. May 2021. https://www.ti.com/lit/pdf/slla272
- `NXP-I2C`: NXP UM10204, *I2C-bus specification and user manual*, Rev. 7.0,
  October 2021. https://www.nxp.com/docs/en/user-guide/UM10204.pdf
- `ST-XTAL`: STMicroelectronics AN2867, *Guidelines for oscillator design on
  STM8AF/AL/S and STM32 MCUs/MPUs*, Rev 25.
  https://www.st.com/resource/en/application_note/an2867-guidelines-for-oscillator-design-on-stm8afals-and-stm32-mcusmpus-stmicroelectronics.pdf
- `TI-ETH`: Texas Instruments SNLA387, *Ethernet PHY PCB Design Layout
  Checklist*, June 2021. https://www.ti.com/lit/pdf/snla387
