# Electronic-product intake checklist

## Product and environment

- User problem, success behavior, prohibited behavior, and intended operator.
- Indoor/outdoor, temperature, humidity, vibration, ingress, cable length, and
  expected lifetime.
- Prototype quantity, production quantity, target board and assembled cost,
  schedule, repairability, and component-lifecycle expectations.

## Electrical architecture

- Every power source, connector, nominal range, transient condition, source
  capability, reverse-polarity or back-power risk, and required isolation.
- Rails and modes: off, startup, programming, normal, sleep, reset, fault, and
  partial-power states.
- External and internal interfaces with direction, voltage domain, data rate,
  likely edge rate, topology, loading, hot-plug behavior, and protection.
- Shared buses or memories with one explicit owner per state and hardware-safe
  defaults before firmware starts.
- Fastest edge rate per interface (not only clock frequency), whether drive
  strength or slew rate is adjustable, and which nets must be terminated.
- EMC and ESD context: applicable emission and immunity standards, system ESD
  test level and method (for example IEC 61000-4-2 or ISO 10605), cable types
  and lengths, enclosure material, and grounding to chassis.
- Mixed-signal content: converters, references, and sensitive analog inputs
  that drive the grounding and partitioning decision.
- Safety context: mains connection, highest voltages, isolation barriers,
  user-accessible parts, applicable product safety standard, overvoltage
  category, pollution degree, maximum operating altitude, and whether conformal
  coating is acceptable.
- Current context: highest continuous and peak currents per path, allowed
  temperature rise, worst-case ambient, and enclosure cooling.
- Host-device ecosystem rules: an accessory for Apple devices needs the current
  Accessory Design Guidelines requirement set (`$design-apple-device-accessory`);
  other ecosystems may have equivalent programs.
- Third-party integration: when others build the board into their product, plan
  an integration document with block diagram, connector layout, pin
  assignments and signal descriptions, mechanical envelope with clearances, and
  power specifications per connector, as in Apple's LPX-40 logic board
  developer note (1996).

## Physical architecture

- Board outline, mounting, enclosure, connector location, controls, indicators,
  antenna, thermal paths, keepouts, clearances, and assembly side limits.
- Programming, boundary/test access, debug connectors, measurement points, and
  replaceable or field-serviceable elements.

## Evidence classes

- `SPEC`: authoritative requirement, standard, official datasheet, or approved
  measured result.
- `TARGET`: project allocation chosen with stated margin.
- `ASSUMPTION`: temporary premise that must be confirmed before its gate.
- `TBD_MEASURE`: quantity that must be measured on the physical system.

Every unresolved item needs an owner, affected stage, and the evidence that
will close it.
