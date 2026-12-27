#!/usr/bin/env python3
"""Minimum trace width from current, IPC-2221 — the same formula as the
KiCad 10 PCB Calculator "Track Width" tool:

    I = k * dT^0.44 * A^0.725     A in mil², k = 0.048 external, 0.024 internal

Source: pcb_calculator/calculator_panels/panel_track_width.cpp (branch 10.0), checked
2026-12-27: 1 A, +10 °C, 35 µm external gives 0.300 mm in both. KiCad's development
branch (after 10.0) moves to an IPC-2152-based method; results there can differ.

Usage: python3 trace_width.py <amps> [--rise 10] [--oz 1] [--internal]
"""
import argparse

MIL = 0.0254  # mm
OZ_MIL = 35e-3 / MIL  # 1 oz/ft² copper = 35 µm


def width_mm(amps, rise, oz, internal):
    k = 0.024 if internal else 0.048
    area_mil2 = (amps / (k * rise ** 0.44)) ** (1 / 0.725)
    return area_mil2 / (oz * OZ_MIL) * MIL


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("amps", type=float, help="continuous current in A (use the peak if it lasts seconds)")
    ap.add_argument("--rise", type=float, default=10.0, help="allowed temperature rise °C (default 10)")
    ap.add_argument("--oz", type=float, default=1.0, help="copper weight oz/ft² (default 1)")
    ap.add_argument("--internal", action="store_true")
    a = ap.parse_args()
    w = width_mm(a.amps, a.rise, a.oz, a.internal)
    layer = "internal" if a.internal else "external"
    print(f"{a.amps} A, +{a.rise} °C, {a.oz} oz, {layer}: min width {w:.3f} mm ({w / MIL:.1f} mil)")
    print("Round up to your fab's grid and never below its minimum trace width. Cross-check in KiCad's calculator.")
