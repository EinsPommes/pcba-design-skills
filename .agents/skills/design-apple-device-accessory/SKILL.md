---
name: design-apple-device-accessory
description: Turn Apple's Accessory Design Guidelines into a traceable requirement set for a hardware accessory used with iPhone, iPad, Apple Watch, AirPods, Apple TV, Apple Vision Pro, or Mac. Use when designing or reviewing cases, chargers, AC power adapters, battery packs, MagSafe or Qi accessories, USB-C accessories, headsets, keyboards, or Bluetooth accessories, and when assigning each applicable requirement to an owner stage and a verification method. Not for app or user-interface design.
---

# Apple Device Accessory Design

Extract every applicable requirement from the current Accessory Design
Guidelines for Apple Devices, give it an owner and a verification method, and
hand it to the other stages. This skill does not replace the guidelines, the
dimensional drawings, or the MFi program documents.

## Ground rules

- Work from the release the user supplies or the current one from Apple. Record
  its identifier (for example `R32 Update 1`) in every requirement row. Device
  lists, current tables, and verification equipment change between releases;
  never reuse them from memory or from an older project.
- Map the guideline keywords: `shall`/`required`/`shall not`/`prohibited` and
  `deprecated` are `[SPEC]` requirements; `should`/`recommended` and their
  negatives need a recorded rationale before deviating; `may`/`optional` are
  choices. Developer-preview content must be retested with final software.
- Dimensional drawings carry additional keep-out and keep-in regions (antennas,
  connectors, controls, sensors, cameras, displays, speakers, microphones,
  inductive charging). Use the drawing for the exact device; it is part of the
  requirement set.
- Some features require Apple MFi Program membership, MFi components, or the
  Accessory Interface Specification. If an applicable feature depends on them
  and the user has no access, mark it `BLOCKED`; never infer their content.
- Compatibility claims, MFi badges, and Apple marks follow Apple's program and
  branding rules. Do not draft claims or labels the user is not authorized to
  use.

## Workflow

1. Read the product brief and the guidelines' terminology and requirements
   chapters. Identify target devices and their operating systems.
2. Classify the accessory: product types (for example cases, adapters, AC power
   adapters, battery packs, headsets, keyboards, storage, MagSafe mounts) and
   features, protocols, transports, modules, components, and connectors it uses.
   Read [references/requirement-areas.md](references/requirement-areas.md) for
   where the electronics-relevant requirements live.
3. Build the applicability matrix: every chapter, applies or not, and why. The
   "All Accessories" chapter always applies.
4. Copy [assets/accessory-requirements.csv](assets/accessory-requirements.csv)
   to `.pcba-workflow/accessory-requirements.csv`. Add one row per applicable
   requirement: section, level, short paraphrase, owner stage, verification
   reference, evidence, and status. Paraphrase; do not copy guideline text
   wholesale.
5. Hand the rows to their owners: product brief (`$plan-electronic-product`),
   circuit (`$design-and-review-circuit`), layout (`$pcb-layout-review`),
   mechanical or firmware owners named by the user, and bench verification
   (`$bring-up-and-validate-pcba`).
6. Run `scripts/validate_accessory_requirements.py` after every change.

## Gate

- `PASS`: every applicable `shall` row has an owner and a verification
  reference, and every row is either verified with evidence or explicitly open
  with an owner.
- `USER_REVIEW`: a `should` deviation awaits a recorded owner decision.
- `BLOCKED`: unknown guideline release, missing dimensional drawing for a
  target device, MFi-dependent requirement without access, or a failed
  verification.

Report the release used, target devices, applicability matrix, open and failed
requirements by owner, and every MFi or drawing dependency.
