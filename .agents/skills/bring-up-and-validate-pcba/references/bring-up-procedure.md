# Bring-up procedure and record contract

Use this reference to plan checks, choose limits, and fill
`pcba-bringup-record-v1`. Limits always come from a named source: the
datasheet of the exact part (`[SPEC]`), the circuit or layout record
(`[TARGET]` with its basis), or the product brief. A check without a sourced
limit can only record an observation; it cannot pass a required check.

## Before power

- Confirm the boards against the release: revision marking, variant, DNP parts,
  polarity, pin 1, rotation of every polarized part, and solder quality at
  fine-pitch and exposed pads.
- Measure resistance from each rail to ground and between rails. Compare boards
  with each other; a value far from its siblings is a finding even when no
  absolute limit exists.
- Check mechanical fit: mounting, connector mating, enclosure, and keepouts.
- Prepare the current limit for first power from the power budget's expected
  quiescent current plus margin, and record the reasoning.

## First power

- Ramp the input from a current-limited supply while watching input current.
  Stop at an unexpected current step, a rail out of limits, or a hot part.
- Measure every rail: DC value, ripple and noise with a short ground connection
  at the measurement point, and sequencing against the circuit review's
  power-up order.
- Verify reset, power-good, and enable behavior, including partial-power states
  the circuit review identified.
- Scan for hot parts during the first minutes and record temperatures with
  ambient.

## Bring-up

- Clocks: frequency, start-up, and amplitude where the oscillator design
  requires it; crystals with the probe loading in mind.
- Programming and debug: connect, identify, program, and verify the image hash.
- Boot straps and default states before firmware runs.
- Interfaces one at a time with a known-good partner or loopback, recording
  data rate, cable, and error count.

## Function, stress, and environment

- Load steps and full load on every rail; converter switch-node ringing,
  efficiency, and thermal steady state where the design records them as
  `[TBD-MEASURE]`.
- Supply-range limits and brown-out behavior.
- Each requirement in the product brief that bench equipment can test.
- Pre-compliance ESD and EMC screening only with the user's equipment and
  method. Record method, levels, and observed behavior; it is not a
  certification result.

## Findings and change routing

| Implied change | Use when the root cause is |
|---|---|
| `product-definition` | the requirement or operating condition was wrong |
| `circuit` / `netlist` | component value, connection, or topology |
| `mpn-package` | the selected part or package |
| `footprint` / `placement` / `routing` | land pattern, placement, or copper |
| `bom` / `cpl` | assembly data |
| `test-setup` | bench, fixture, cable, probe, or test firmware |

Severity follows the circuit review scale: critical, major, minor,
information. A suspected cause stays `suspected` until a confirming
measurement or rework shows it.

## Record contract: `pcba-bringup-record-v1`

- `release_manifest`: `path` relative to the record and uppercase `sha256`.
- `boards`: list of serials or identifiers covered by this record.
- `hazardous_voltage_present` (boolean) and `hazardous_voltage_authorization`
  (list of evidence; required and non-empty when hazardous voltage is present).
- `checks`: each with `id`, `phase` (`unpowered`, `first_power`, `bring_up`,
  `function`, `pre_compliance`), `required` (boolean), `status` (`PASS`,
  `FAIL`, `BLOCKED`, `NOT_RUN`), optional `measurement` (`value`, `unit`,
  `limit_min` and/or `limit_max`, `limit_source`, `instrument`, `conditions`),
  and `evidence` (list of files).
- `tbd_measure_items`: each with `id`, `source` (where the item was declared),
  and `closed_by` (a check id, or null while open).
- `findings`: each with `id`, `check_id`, `severity`, `description`,
  `implied_change`, and `status` (`open`, `resolved`, `accepted`).
- `gate`: declared `PASS`, `USER_REVIEW`, or `BLOCKED`; the validator derives the
  gate and rejects a mismatch.
