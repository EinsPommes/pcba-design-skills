# Altium adapter notes

Where the layout and release evidence lives in Altium Designer, mapped from the
chapter structure of the Altium Designer 24 practice handbook [ADPH]. The
available reading sample contains mostly user-interface chapters; the rule,
stackup, and output chapters are known from its table of contents only. Confirm
behavior in the installed Altium version and its documentation.

## Source of truth and change flow

- The PCB project (`.PrjPcb`) groups schematic and PCB documents; project
  options hold ERC settings, the ECO log path, and parameters [ADPH: project
  chapters].
- Schematic-to-PCB transfer runs as Engineering Change Orders (ECO); each change
  can be excluded and the ECO log is a plain-text record [ADPH: glossary,
  design synchronization]. Archive the ECO report as connectivity-change
  evidence.
- Do not edit binary PCB documents with generic parsers; use native exports or
  automation.

## Rules and constraints

- Rules are defined in the PCB Rules and Constraints Editor or the Constraint
  Manager, with rule priority, scope queries, a clearance matrix, and constraint
  sets [ADPH: PCB rules, Constraint Manager]. Record the priority order and
  scope of every rule that encodes a `[SPEC]` value, just as with KiCad rule
  order.
- Object classes (net, component, structure classes) and net classes from
  schematic directives define rule scopes [ADPH: classes].
- Rooms can act as component keep-outs and as rule scopes, including in
  multi-channel designs [ADPH: rooms]. Treat a room-scoped rule like an
  area-scoped rule: verify its extent.
- Layer stack and materials are defined in the Layer Stack Manager with material
  libraries [ADPH: stackup]. Controlled impedance still needs the
  fabricator's confirmation.

## Verification

- Run DRC and the PCB Health Check monitor; archive both reports
  [ADPH: DRC, PCB Health Check]. Classify every waived violation narrowly.
- Variants and multi-channel designs change the physical designators and the
  populated set [ADPH: variants, multi-channel]; review the variant that will be
  built.

## Release outputs

- Production data is defined in OutputJob files with containers (PDF, folder
  structure, video), and the Project Releaser builds a release package
  [ADPH: production data, output containers, Project Releaser].
- Output types include Gerber and Gerber X2, NC drill, ODB++, IPC-2581,
  pick-and-place, BOM, STEP, DXF/DWG, and Draftsman fabrication and assembly
  drawings [ADPH: output data types, Draftsman].
- Archive the OutputJob file with the release so the export is reproducible.

## Source

- `ADPH`: Michael Moser, *Altium Designer Praxis-Handbuch Teil 1: Grundlagen*,
  Version AD 24, Würth Elektronik / Swiridoff, 2024 (reading sample; table of
  contents).
