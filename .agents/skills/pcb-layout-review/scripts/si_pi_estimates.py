#!/usr/bin/env python3
"""First-order signal- and power-integrity estimates for review records.

Every result is a planning estimate. Record it as [TARGET] with its stated
basis; release values need a field solver, the exact datasheet, the
fabricator's stackup, or measurement.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from typing import Any


SPEED_OF_LIGHT_MM_PER_PS = 0.299792458
MIN_DECOUPLING_VALUE_RATIO = 10.0
EVIDENCE_CLASS = "TARGET (first-order estimate)"
BASIS_TRANSMISSION_LINE = "Infineon AP24026 sec. 3.2.1: critical length = t_r / (2 * t_pd)"
BASIS_TERMINATION = "TI SCAA082A sec. 1.3.2; Infineon AP24026 sec. 3.2.1"
BASIS_DECOUPLING = "Infineon AP24026 sec. 3.1.2.1 decoupling calculation"
BASIS_ANTI_RESONANCE = "Infineon AP24026 sec. 3.1.2.1: parallel values at least a factor of 10 apart"
BASIS_TRACE_WIDTH = "IPC-2221 relation as implemented in the KiCad 9.0 PCB Calculator Track Width tool"
BASIS_I2C_PULLUP = "NXP UM10204 Rev. 7.0 sec. 7.1 and Table 10"
BASIS_CRYSTAL_LOAD = "ST AN2867 sec. 3.3: CL = CL1*CL2/(CL1+CL2) + Cs"

MICRONS_PER_MIL = 25.4
IPC2221_K_EXTERNAL = 0.048
IPC2221_K_INTERNAL = 0.024
IPC2221_TEMPERATURE_EXPONENT = 0.44
IPC2221_AREA_EXPONENT = 0.725
KICAD_TRACK_WIDTH_LIMITS = {"external_max_a": 35.0, "internal_max_a": 17.5, "max_rise_c": 100.0, "max_width_mil": 400.0}
I2C_RISE_TIME_THRESHOLD_FACTOR = 0.8473


@dataclass(frozen=True)
class I2cMode:
    max_rise_time_ns: float
    max_bus_capacitance_pf: float
    max_low_voltage_v: float
    low_level_sink_current_ma: float


I2C_MODES = {
    "standard": I2cMode(max_rise_time_ns=1000, max_bus_capacitance_pf=400, max_low_voltage_v=0.4, low_level_sink_current_ma=3),
    "fast": I2cMode(max_rise_time_ns=300, max_bus_capacitance_pf=400, max_low_voltage_v=0.4, low_level_sink_current_ma=3),
    "fast-plus": I2cMode(max_rise_time_ns=120, max_bus_capacitance_pf=550, max_low_voltage_v=0.4, low_level_sink_current_ma=20),
}


def delay_ps_per_mm_from_effective_permittivity(effective_permittivity: float) -> float:
    return math.sqrt(effective_permittivity) / SPEED_OF_LIGHT_MM_PER_PS


def critical_length_mm(rise_time_ps: float, delay_ps_per_mm: float) -> float:
    return rise_time_ps / (2.0 * delay_ps_per_mm)


def reflection_coefficient(load_ohm: float, line_impedance_ohm: float) -> float:
    return (load_ohm - line_impedance_ohm) / (load_ohm + line_impedance_ohm)


def series_termination_ohm(line_impedance_ohm: float, driver_impedance_ohm: float) -> float:
    if driver_impedance_ohm >= line_impedance_ohm:
        raise ValueError("driver impedance already meets or exceeds the line impedance; no series resistor applies")
    return line_impedance_ohm - driver_impedance_ohm


def target_impedance_ohm(rail_voltage_v: float, allowed_ripple_fraction: float, transient_current_a: float) -> float:
    return rail_voltage_v * allowed_ripple_fraction / transient_current_a


def minimum_capacitance_f(target_impedance: float, regulator_bandwidth_hz: float) -> float:
    return 1.0 / (2.0 * math.pi * regulator_bandwidth_hz * target_impedance)


def anti_resonance_risks(capacitor_values_nf: list[float]) -> list[dict[str, float]]:
    """Return adjacent distinct value pairs closer than one decade, largest value first.

    Identical values in parallel share one self-resonance and form no
    anti-resonance between each other, so duplicates are ignored.
    """
    ordered = sorted(set(capacitor_values_nf), reverse=True)
    risks = []
    for larger, smaller in zip(ordered, ordered[1:]):
        ratio = larger / smaller
        if ratio < MIN_DECOUPLING_VALUE_RATIO:
            risks.append({"larger_nf": larger, "smaller_nf": smaller, "ratio": round(ratio, 3)})
    return risks


def ipc2221_trace_width_mil(current_a: float, temperature_rise_c: float, copper_thickness_mil: float, external: bool) -> float:
    k = IPC2221_K_EXTERNAL if external else IPC2221_K_INTERNAL
    area_sq_mil = (current_a / (k * temperature_rise_c ** IPC2221_TEMPERATURE_EXPONENT)) ** (1 / IPC2221_AREA_EXPONENT)
    return area_sq_mil / copper_thickness_mil


def trace_width_validity_warnings(current_a: float, temperature_rise_c: float, width_mil: float, external: bool) -> list[str]:
    limits = KICAD_TRACK_WIDTH_LIMITS
    current_limit = limits["external_max_a"] if external else limits["internal_max_a"]
    warnings = []
    if current_a > current_limit:
        warnings.append(f"current above the stated validity limit of {current_limit} A")
    if temperature_rise_c > limits["max_rise_c"]:
        warnings.append(f"temperature rise above {limits['max_rise_c']} degC")
    if width_mil > limits["max_width_mil"]:
        warnings.append(f"width above {limits['max_width_mil']} mil")
    return warnings


def i2c_pullup_range_ohm(supply_v: float, bus_capacitance_pf: float, mode: I2cMode) -> tuple[float, float]:
    minimum = (supply_v - mode.max_low_voltage_v) / (mode.low_level_sink_current_ma * 1e-3)
    maximum = (mode.max_rise_time_ns * 1e-9) / (I2C_RISE_TIME_THRESHOLD_FACTOR * bus_capacitance_pf * 1e-12)
    return minimum, maximum


def symmetric_crystal_capacitor_pf(load_capacitance_pf: float, stray_capacitance_pf: float) -> float:
    if stray_capacitance_pf >= load_capacitance_pf:
        raise ValueError("stray capacitance already meets or exceeds the crystal load capacitance")
    return 2.0 * (load_capacitance_pf - stray_capacitance_pf)


def positive_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError(f"must be a positive finite number: {text}")
    return value


def fraction(text: str) -> float:
    value = positive_float(text)
    if value >= 1:
        raise argparse.ArgumentTypeError(f"must be a fraction between 0 and 1: {text}")
    return value


def report(inputs: dict[str, Any], results: dict[str, Any], basis: str) -> dict[str, Any]:
    return {"evidence_class": EVIDENCE_CLASS, "basis": basis, "inputs": inputs, "results": results}


def run_transmission_line(args: argparse.Namespace) -> dict[str, Any]:
    if args.delay_ps_per_mm is not None:
        delay = args.delay_ps_per_mm
        delay_source = "stated delay per length"
    else:
        delay = delay_ps_per_mm_from_effective_permittivity(args.effective_permittivity)
        delay_source = "derived from effective permittivity"
    critical = critical_length_mm(args.rise_time_ps, delay)
    results: dict[str, Any] = {
        "delay_ps_per_mm": round(delay, 4),
        "delay_source": delay_source,
        "critical_length_mm": round(critical, 2),
    }
    if args.length_mm is not None:
        results["route_delay_ps"] = round(args.length_mm * delay, 1)
        results["treat_as_transmission_line"] = args.length_mm > critical
    return report(vars_without_handler(args), results, BASIS_TRANSMISSION_LINE)


def run_termination(args: argparse.Namespace) -> dict[str, Any]:
    results: dict[str, Any] = {}
    if args.load_ohm is not None:
        results["reflection_coefficient_at_load"] = round(reflection_coefficient(args.load_ohm, args.z0_ohm), 4)
    if args.driver_ohm is not None:
        results["reflection_coefficient_at_driver"] = round(reflection_coefficient(args.driver_ohm, args.z0_ohm), 4)
        results["series_termination_ohm"] = round(series_termination_ohm(args.z0_ohm, args.driver_ohm), 2)
    if not results:
        raise ValueError("provide --load-ohm and/or --driver-ohm")
    return report(vars_without_handler(args), results, BASIS_TERMINATION)


def run_decoupling(args: argparse.Namespace) -> dict[str, Any]:
    impedance = target_impedance_ohm(args.rail_v, args.ripple_fraction, args.transient_a)
    capacitance = minimum_capacitance_f(impedance, args.regulator_bandwidth_hz)
    results = {
        "allowed_ripple_v": round(args.rail_v * args.ripple_fraction, 6),
        "target_impedance_ohm": round(impedance, 6),
        "minimum_board_capacitance_uf": round(capacitance * 1e6, 4),
    }
    return report(vars_without_handler(args), results, BASIS_DECOUPLING)


def run_anti_resonance(args: argparse.Namespace) -> dict[str, Any]:
    risks = anti_resonance_risks(args.values_nf)
    results = {"close_value_pairs": risks, "decade_spacing_ok": not risks}
    return report(vars_without_handler(args), results, BASIS_ANTI_RESONANCE)


def run_trace_width(args: argparse.Namespace) -> dict[str, Any]:
    thickness_mil = args.copper_um / MICRONS_PER_MIL
    results: dict[str, Any] = {}
    for layer, external in (("external", True), ("internal", False)):
        width_mil = ipc2221_trace_width_mil(args.current_a, args.temperature_rise_c, thickness_mil, external)
        results[layer] = {
            "width_mm": round(width_mil * MICRONS_PER_MIL / 1000, 4),
            "width_mil": round(width_mil, 2),
            "outside_stated_validity": trace_width_validity_warnings(args.current_a, args.temperature_rise_c, width_mil, external),
        }
    results["note"] = "IPC-2221 is conservative for many cases; IPC-2152 is the newer method"
    return report(vars_without_handler(args), results, BASIS_TRACE_WIDTH)


def run_i2c_pullup(args: argparse.Namespace) -> dict[str, Any]:
    mode = I2C_MODES[args.mode]
    minimum, maximum = i2c_pullup_range_ohm(args.supply_v, args.bus_capacitance_pf, mode)
    results = {
        "rp_min_ohm": round(minimum, 1),
        "rp_max_ohm": round(maximum, 1),
        "feasible": minimum <= maximum and args.bus_capacitance_pf <= mode.max_bus_capacitance_pf,
        "bus_capacitance_within_mode_limit": args.bus_capacitance_pf <= mode.max_bus_capacitance_pf,
        "mode_limits": vars(mode),
    }
    return report(vars_without_handler(args), results, BASIS_I2C_PULLUP)


def run_crystal_load(args: argparse.Namespace) -> dict[str, Any]:
    capacitor = symmetric_crystal_capacitor_pf(args.load_capacitance_pf, args.stray_capacitance_pf)
    results = {"each_external_capacitor_pf": round(capacitor, 3), "assumes": "CL1 = CL2"}
    return report(vars_without_handler(args), results, BASIS_CRYSTAL_LOAD)


def vars_without_handler(args: argparse.Namespace) -> dict[str, Any]:
    return {key: value for key, value in vars(args).items() if key not in {"handler", "command"}}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    line = commands.add_parser("transmission-line", help="critical length from rise time and delay")
    line.add_argument("--rise-time-ps", type=positive_float, required=True)
    delay = line.add_mutually_exclusive_group(required=True)
    delay.add_argument("--delay-ps-per-mm", type=positive_float)
    delay.add_argument("--effective-permittivity", type=positive_float)
    line.add_argument("--length-mm", type=positive_float)
    line.set_defaults(handler=run_transmission_line)

    termination = commands.add_parser("termination", help="reflection coefficients and series termination")
    termination.add_argument("--z0-ohm", type=positive_float, required=True)
    termination.add_argument("--load-ohm", type=positive_float)
    termination.add_argument("--driver-ohm", type=positive_float)
    termination.set_defaults(handler=run_termination)

    decoupling = commands.add_parser("decoupling", help="target impedance and minimum board capacitance")
    decoupling.add_argument("--rail-v", type=positive_float, required=True)
    decoupling.add_argument("--ripple-fraction", type=fraction, required=True)
    decoupling.add_argument("--transient-a", type=positive_float, required=True)
    decoupling.add_argument("--regulator-bandwidth-hz", type=positive_float, required=True)
    decoupling.set_defaults(handler=run_decoupling)

    anti_resonance = commands.add_parser("anti-resonance", help="flag parallel capacitor values closer than one decade")
    anti_resonance.add_argument("--values-nf", type=positive_float, nargs="+", required=True)
    anti_resonance.set_defaults(handler=run_anti_resonance)

    trace = commands.add_parser("trace-width", help="IPC-2221 trace width for a current and temperature rise")
    trace.add_argument("--current-a", type=positive_float, required=True)
    trace.add_argument("--temperature-rise-c", type=positive_float, required=True)
    trace.add_argument("--copper-um", type=positive_float, required=True, help="finished copper thickness")
    trace.set_defaults(handler=run_trace_width)

    i2c = commands.add_parser("i2c-pullup", help="I2C pull-up resistor range")
    i2c.add_argument("--supply-v", type=positive_float, required=True)
    i2c.add_argument("--bus-capacitance-pf", type=positive_float, required=True)
    i2c.add_argument("--mode", choices=sorted(I2C_MODES), required=True)
    i2c.set_defaults(handler=run_i2c_pullup)

    crystal = commands.add_parser("crystal-load", help="symmetric Pierce load capacitors")
    crystal.add_argument("--load-capacitance-pf", type=positive_float, required=True)
    crystal.add_argument("--stray-capacitance-pf", type=positive_float, required=True)
    crystal.set_defaults(handler=run_crystal_load)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        output = args.handler(args)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
