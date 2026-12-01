---
name: bring-up-and-validate-pcba
description: Plan and record the first power-up, bring-up, and validation of delivered PCBA boards against one frozen release. Use when boards arrive, before first power, for current-limited power-up, rail/clock/reset/programming checks, interface and load tests, closing TBD-MEASURE items, thermal and ESD/EMC pre-compliance checks, or turning bench failures into classified findings that invalidate the right upstream gates.
---

# PCBA Bring-Up and Validation

Prove that the built board behaves as the reviewed design claims. Measurements
are evidence; a board that "seems to work" is not. Bind every result to one
release and board serial, and default artifacts to `.pcba-workflow/`.

## Safety boundary

- Claude plans, records, and interprets; the user operates the bench. Never
  instruct energizing a board without the user's explicit go-ahead for that
  step.
- If the board carries mains or any hazardous voltage, require the user's
  explicit confirmation that a qualified person performs the work with
  appropriate equipment, record it in the bring-up record, and stop at
  `BLOCKED` without it.
- Start every power-up current-limited from a lab supply when the design
  permits, with limits derived from the power budget.

## Start

1. Read repository instructions, the release manifest, circuit review, layout
   review, product brief, power budget, sourcing lock, and every `[TARGET]` and
   `[TBD-MEASURE]` item.
2. Verify the release manifest hash and that the delivered boards match its
   revision, variant, and DNP policy. Stop on any mismatch.
3. Read [references/bring-up-procedure.md](references/bring-up-procedure.md) and
   write the test plan before the first measurement: check id, phase, required
   or optional, limits with their source, instrument, and conditions.
4. Copy [assets/bringup-record.example.json](assets/bringup-record.example.json)
   to `.pcba-workflow/bringup-record.json` and fill it as work proceeds.

## Execute in phases

1. **Unpowered:** visual and assembly inspection, polarity and pin 1, rail-to-
   ground resistance, shorts between rails, connector and mechanical fit.
2. **First power:** current-limited ramp, input current against the budget,
   every rail value and ripple, sequencing, reset and power-good behavior,
   temperature scan of regulators and loads.
3. **Bring-up:** clocks, programming and debug access, boot straps, firmware
   start, then each interface in isolation.
4. **Function and stress:** load steps, full-load thermal steady state, supply
   range limits, and every requirement the product brief states.
5. **Pre-compliance (when in scope):** ESD and EMC screening with the method the
   user's lab supports. Pre-compliance screens risk; it never certifies.

Stop a phase when a required check fails and record the finding before
continuing. Never raise a current limit, bypass protection, or rework a board to
make a check pass without recording it.

## Classify findings

For every failure, record the observed result, expected limit and source,
suspected cause, severity, and the upstream change it implies using the program
manager's change names (`product-definition`, `netlist`, `circuit`,
`mpn-package`, `footprint`, `placement`, `routing`, `bom`, `cpl`), or
`test-setup` when the bench, fixture, or firmware caused it. Hand design
changes to `$manage-pcba-program` for invalidation; do not edit design sources
here.

## Gate

Run `scripts/validate_bringup_record.py` on the record. It recomputes the
manifest hash, checks limits and evidence, and derives the gate:

- `PASS`: every required check passed within its sourced limits, every
  `[TBD-MEASURE]` item is closed by a passing check, and no critical or major
  finding is open.
- `USER_REVIEW`: only minor findings or accepted deviations remain.
- `BLOCKED`: anything else, including a hash mismatch or missing hazardous-
  voltage authorization.

A new release requires a new bring-up record. Report the derived gate, open
findings with their implied changes, closed and open measurement items, and the
boards and serials covered.
