# Where the electronics-relevant requirements live

Orientation for Accessory Design Guidelines for Apple Devices, release R32
Update 1 [ADG]. Section numbers and content change between releases. Confirm
every item in the release you work from, and cite that release's section
numbers in the requirement set. The paraphrases below are reading aids, not
requirement text.

## Always applicable: All Accessories (chapter 4)

- No scratching or damage; abrasive or hard surfaces stay off the active
  display area (4.1).
- Working with one device today is not compliance evidence; use the
  guidelines' test procedures where available and test against beta software
  (4.2, 4.3).
- Accessories meant for user-supplied cables and power adapters must work with
  any specification-compliant cable and adapter, including connector overmold
  clearance and cable DC resistance and signal integrity; test with many cables
  and lengths (4.5).
- Minimize coupling of device RF noise into audio paths ("TDMA noise") (4.6).
- Remain compliant with attachments such as mounts or chargers (4.7).
- Avoid magnets and metal unless a chapter requires them; do not disturb the
  compass, autofocus, or optical image stabilization (4.8).
- RF performance (4.9): avoid metals, conductive coatings, and high-permittivity
  materials (the guideline names relative permittivity above 5) near antenna
  keep-outs; do not excessively degrade TRP or EIS in any accessory state; follow
  low-emission practice for active electronics (shield digital circuits and
  clocks, decouple, filter off-board signals, keep ground planes intact,
  minimize loop areas, terminate cable shields); do not degrade NFC.
- Supported temperature range at least that of every claimed device (4.10).
- Tripod threads, anthropometrics, and other mechanical items (4.11, 4.12).

These RF and emission items connect directly to the layout skill's EMC
references; record them as layout-owned rows.

## Power

- AC power adapters (chapter 10): switching-frequency floors at defined loads
  to protect touchscreen and audio behavior, a recommended Y capacitor limit,
  bridge-rectifier impedance stability with an example network, input fuse, and
  output short-circuit fold-back. These are circuit-owned rows, and they sit on
  top of the product safety standard, never instead of it.
- Battery packs (chapter 11) provide power through the device-power chapters.
- Accessory power drawn from the device over USB-C (chapter 24): comply with the
  USB Type-C Cable and Connector Specification named there; available current
  depends on the device model and method (default, Type-C current, PD) and is
  listed per device in the release's table; VCONN-capable USB 2.0 accessories
  must also run from VBUS; verification measures peak current under full
  activity.
- Device power over USB-C (chapter 34): provide power at all times unless the
  user turns the accessory off; identify and report the external source's
  capability and derate for the accessory's own consumption; change the offered
  power only for the listed reasons.
- Inductive power (chapter 36): Qi certification at the version the release
  names; MagSafe device list; clearance outside the magnetic attach area.
- MagSafe attach (chapter 41): case and accessory magnet arrays, recommended
  vendors, enclosure geometry, DC shield material properties, and verification.

## Connectors

- USB-C plug (chapter 62): plug interface per the USB Type-C specification,
  enclosure size limits and full radii for case compatibility; when drawing
  power, identify Type-C current sources and dedicated charging ports, draw no
  more than 100 mA before enumeration and request no more than 500 mA in the
  descriptor; when providing power, at least 15 W (3 A at 5 V) and Type-C current
  support. Verification uses a list of Apple adapters, a Mac, and an iPad.
- USB-C receptacle (chapter 63): same power rules, a recommended accessory
  keep-out around the receptacle, and cable/adapter verification matrices.
- USB-A receptacle (61), USB-B receptacles (4.4, Battery Charging 1.2), 3.5 mm
  headset plug (64).

## Audio and headsets

- Headsets (chapter 12): audio interface options, three-button remote behavior,
  specific MEMS microphone and resistor pairs for the analog remote transmitter,
  USB descriptor settings, and verification including microphone position.
- Apple USB-C analog headset module and remote transmitter components
  (chapters 58, 59): mechanical, pad assignments, electrical, shields.

## Wireless

- Bluetooth Classic (chapter 56): Secure Simple Pairing, Extended Inquiry
  Response with local name and TX power, accurate Class of Device, role and
  topology behavior, profiles.
- Bluetooth Low Energy (chapter 57): roles, advertising, connection parameters,
  privacy, pairing, MTU, services.
- Wi-Fi Aware (chapter 55) and feature chapters such as battery reporting
  (31-33) and out-of-band pairing (45).

## Product-type chapters

Cases (5) cover product design, acoustics, sensors, haptics, magnetic
interference, Touch ID, camera, reliability, environmental, and verification.
Keyboards, braille displays, storage, AirPods, Vision Pro, spatial accessories,
watch bands, and mounts have their own chapters (6-23). Read every chapter
for the product types in the applicability matrix.

## Source

- `ADG`: Apple Inc., *Accessory Design Guidelines for Apple Devices*, Release
  R32 Update 1. Use and distribution are subject to the terms stated in the
  document. https://developer.apple.com/accessories/
- Dimensional drawings:
  https://developer.apple.com/accessories/dimensional-drawings/
- Apple MFi Program: https://mfi.apple.com
