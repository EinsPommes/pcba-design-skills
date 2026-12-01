# KiCad output settings that commonly break a release

KiCad-specific detail for [eda-release-adapters.md](eda-release-adapters.md),
based on the KiCad 9.0 PCB Editor and CLI manuals [KICAD-PCB; KICAD-CLI].
Confirm every option against the installed release and the manufacturer's
current instructions. Record the KiCad version and the exact settings, jobset,
or command lines in the release manifest evidence.

## Reproducible exports

- Prefer a saved jobset (`.kicad_jobset`) or explicit `kicad-cli` commands over
  manual dialog clicks. Run a jobset with
  `kicad-cli jobset run --stop-on-error --file <jobset> <project.kicad_pro>`
  [KICAD-CLI]. Without `--stop-on-error`, later jobs continue after a failure.
- Run DRC from the same frozen revision with `kicad-cli pcb drc
  --schematic-parity --severity-all --exit-code-violations` and archive the
  report [KICAD-CLI].

## Before plotting

- Enable *Check zone fills before plotting* in the GUI. Teardrops are zones and
  are refilled with them [KICAD-PCB].
- Use one drill/place origin for Gerber, drill, and position files, or none
  consistently; mixed origins shift drills or parts.
- Via tenting is a board setting with per-via overrides in 9.0, no longer a
  plot checkbox [KICAD-PCB]. Check that the exported mask matches the intent.

## Gerber

- `kicad-cli pcb export gerbers` writes one file per layer; the single-file
  `pcb export gerber` is deprecated in 9.0 and removed in 10.0 [KICAD-CLI].
- Do not plot the border and title block on fabrication layers.
- Generate the Gerber job file (`.gbrjob`); it carries stackup, material, and
  finish information.
- Keep X2 attributes and netlist attributes unless the manufacturer's CAM
  rejects them (`--no-x2`, `--no-netlist` exist for that case) [KICAD-CLI].
- Use the manufacturer's coordinate format (`--precision` 5 or 6). Disable
  aperture macros and plot Edge.Cuts on all layers only on the manufacturer's
  instruction.

## Drill

- Excellon with plated and non-plated holes in separate files unless the
  manufacturer asks for a merged file.
- Oval holes: in `kicad-cli pcb export drill`, `--excellon-oval-format` accepts
  `route` or `alternate`, and the CLI manual lists `alternate` as default
  [KICAD-CLI]. Set the option explicitly to what the manufacturer requires; do
  not rely on a default that may differ from the GUI.
- Never mirror the Y axis for third-party fabrication. Generate a drill map
  (`--generate-map`) for the independent viewer check.

## ODB++ and IPC-2581

- GUI: File > Fabrication Outputs > ODB++ or IPC-2581 [KICAD-PCB].
- CLI: `kicad-cli pcb export odb` (compression none, zip, or tgz; units mm or
  in) and `kicad-cli pcb export ipc2581` (version B or C, BOM column mapping for
  manufacturer and distributor part numbers) [KICAD-CLI].
- A structured package still needs BOM and assembly evidence in the manifest,
  and an independent viewer check.

## Position (CPL) and BOM

- Choose units, single or per-side files, and whether through-hole parts are
  included according to the assembler's requirements. Set units explicitly on
  the command line instead of relying on defaults; check `kicad-cli pcb export
  pos --help` for the installed version.
- The BOM comes from the schematic (`kicad-cli sch export bom`) [KICAD-CLI].
- Footprints with *Exclude from position files* or *Exclude from bill of
  materials* do not appear; reconcile those flags against the DNP policy and the
  sourcing lock before release.
- Rotation and origin conventions still require supplier-side calibration in the
  order stage; a KiCad export is not proof of correct placement.

## Additional evidence

- IPC-D-356 netlists (`pcb export ipcd356`) support bare-board electrical test
  when the manufacturer accepts them.
- `kicad-cli pcb render` and `pcb export step` provide reproducible top, bottom,
  and mechanical evidence from the frozen board.

## Sources

- `KICAD-PCB`: KiCad 9.0 PCB Editor reference manual.
  https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html
- `KICAD-CLI`: KiCad 9.0 command-line interface manual.
  https://docs.kicad.org/9.0/en/cli/cli.html
