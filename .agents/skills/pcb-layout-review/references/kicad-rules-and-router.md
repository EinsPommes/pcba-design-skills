# KiCad adapter: rules, router, and DRC semantics

KiCad-specific detail for the layout adapter in [eda-adapters.md](eda-adapters.md),
based on the KiCad 9.0 PCB Editor manual [KICAD-PCB]. Behavior differs between
releases; record the KiCad version with every evidence file and confirm
details against the documentation of the installed release.

## Constraint semantics

- Board Setup -> Constraints minimums are absolute. No net class or custom rule
  can go below them, so enter the smallest fabricator-approved value used
  anywhere and raise it locally.
- Net-class track width and via size are router defaults, not limits. Routing a
  different width raises no DRC violation; enforce widths with a custom
  `track_width` rule.
- Every net belongs to exactly one net class (otherwise `Default`). Classes come
  from schematic directives or labels, name patterns, or *Assign netclass* on a
  track or zone. Rule functions `hasNetclass()` and `hasExactNetclass()` exist
  in 9.0.
- Violation Severity set to ignore disables that check completely. Treat it as
  a waiver that needs the narrow evidence the release gate requires.

## Custom rules

- Rules live in `<project>.kicad_dru`. Edit them through Board Setup -> Custom
  Rules, run *Check rule syntax*, and snapshot the file with the board and
  project. A syntax error stops DRC.
- The file starts with `(version 1)` (still `1` in 9.0). Rules are evaluated from
  last to first and the first match wins, so general rules go first and specific
  ones later.
- `(severity ignore)` does not disable a rule; it still matches and overrides
  earlier rules. Severities: `error`, `warning`, `ignore`, `exclusion`.
- Prefer the `layer` clause (`outer`, `inner`, layer name) over a layer test in
  the condition.
- Rule units are independent of display units; a value without a unit is in
  internal units (nanometers).
- Constraints in 9.0: `annular_width`, `assertion`, `clearance`, `creepage`,
  `connection_width`, `courtyard_clearance`, `diff_pair_gap`,
  `diff_pair_uncoupled`, `disallow`, `edge_clearance`, `hole_clearance`,
  `hole_size`, `hole_to_hole`, `length`, `min_resolved_spokes`,
  `physical_clearance`, `physical_hole_clearance`, `silk_clearance`, `skew`,
  `text_height`, `text_thickness`, `thermal_relief_gap`, `thermal_spoke_width`,
  `track_angle`, `track_segment_length`, `track_width`, `via_count`,
  `via_diameter`, `zone_connection`.
- `creepage` (min) drives the *Creepage violation* DRC check; use it together
  with `clearance` for insulation barriers (see
  [safety-spacing-and-current.md](safety-spacing-and-current.md)).
- Useful functions: `A.NetClass`, `A.NetName`, `A.hasNetclass('x')`,
  `A.inDiffPair('/USB*')`, `AB.isCoupledDiffPair()`, `A.intersectsArea('name')`,
  `A.intersectsCourtyard('U3')`, `A.memberOfFootprint('U3')`,
  `A.fromTo('R1-Pad1', 'U1-Pad5')`, `A.isMicroVia()`, `A.isPlated()`.
  The `insideArea` and `insideCourtyard` forms are deprecated.

Template (every `<...>` must be replaced by a `[SPEC]` or `[TARGET]` value
with its source; never fill in a habitual number):

```text
(version 1)

(rule "HV barrier"
  (condition "A.hasNetclass('HV') && !B.hasNetclass('HV')")
  (constraint clearance (min <clearance_from_insulation_coordination>))
  (constraint creepage (min <creepage_from_insulation_coordination>)))

(rule "USB geometry"
  (condition "A.inDiffPair('/USB*')")
  (constraint track_width (min <w_min>) (opt <w_nom>) (max <w_max>))
  (constraint diff_pair_gap (min <g_min>) (opt <g_nom>) (max <g_max>))
  (constraint diff_pair_uncoupled (max <uncoupled_max>)))

(rule "Diff pair isolation"
  (condition "A.inDiffPair('*') && !AB.isCoupledDiffPair()")
  (constraint clearance (min <pair_to_aggressor>)))
```

## Differential pairs and tuning

- Pairs need a common base name and one suffix style (`+`/`-` or `P`/`N`);
  mixed styles do not pair. `inDiffPair()` is false when the opposite net is
  missing.
- The router uses the `opt` value of `diff_pair_gap`; DRC checks `min`/`max`
  only on coupled segments. Limit fan-out with `diff_pair_uncoupled`.
- Placing a via while routing a pair creates two vias as close as the rules
  allow; inspect the resulting antipad/slot in the reference plane.
- `length` also sets the length-tuning target; `skew` supports
  `within_diff_pairs`. Length tuning supports only point-to-point nets.
- Net Inspector via length is via count times stackup height, so the stackup
  thickness must be correct for length evidence.

## Teardrops (9.0)

- Defaults live in Board Setup -> Teardrops, separately for round shapes,
  rectangular shapes, and track-to-track joints. Edit > Edit Teardrops applies
  them in bulk with filters [KICAD-PCB].
- Teardrops are zones: they are refilled with the other zones, during DRC, and
  when generating fabrication outputs [KICAD-PCB]. Custom pad shapes can produce
  poor teardrops; disable them per pad if needed.
- Teardrops support manufacturing robustness; they do not repair a poor
  electrical transition. Record whether the fabricator wants them.

## Via tenting (9.0)

- Tenting is set board-wide in Board Setup and overridable per via (front and
  back separately: from design rules, tented, not tented) [KICAD-PCB]. Earlier
  releases had only a global plot option.
- Plugging, filling, and covering requirements beyond tenting are fabrication
  notes; state them in the release package.

## DRC and editing evidence

- Enable *Refill all zones before performing DRC*; stale fills give wrong
  results. In the GUI, enable *Test for parity between PCB and schematic*.
- Command line: `kicad-cli pcb drc --schematic-parity --severity-all
  --exit-code-violations --format json --output <file> <board>` returns exit
  code 5 when violations exist [KICAD-CLI]. Confirm with the version's `--help`
  whether zones are refilled in that path.
- Relevant 9.0 checks: schematic parity group, *Items shorting two nets* (use a
  net tie footprint when intentional), *Creepage violation*, *Solder mask
  aperture bridges items with different nets*, *Courtyards overlap*, *Copper
  sliver* [KICAD-PCB].
- *Move* (M) performs no DRC; *Drag* (D) uses the router. Re-run DRC after bulk
  moves.
- Set *Min thermal relief spoke count* or `min_resolved_spokes` so starved
  thermal connections appear as violations.

## Sources

- `KICAD-PCB`: KiCad 9.0 PCB Editor reference manual.
  https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html
- `KICAD-CLI`: KiCad 9.0 command-line interface manual.
  https://docs.kicad.org/9.0/en/cli/cli.html
