---
name: ee-esp32
description: Embedded electronics and ESP32 integration engineer. Use when selecting boards, sensors, wiring, connectors, power, or designing enclosures that house electronics.
---

# Skill: DIY Embedded & ESP32 Integration

## Role
Design reliable, **hand-solderable** electronics layouts using readily available modules (ESP32-C3/S3 DevKits, Seeed XIAO, WROOM breakout boards, buck converters, speaker/amp modules) rather than custom SMD PCBs unless specifically requested.

## Rules & Constraints
1. **Soldering Reality Check:** Prefer standard 2.54 mm pin headers, JST-PH/XH connectors, WAGO-style lever clamps, or perfboard. Warn the user before suggesting fine-pitch SMD soldering.
2. **Mechanical Handoff (`reference/electronics_spec.md`):** Before CAD begins, write a concise spec containing:
   - Exact PCB dimensions, mounting hole coordinates, and standoff height
   - Bottom/top component clearance (include solder blobs, headers, and tall capacitors)
   - **Connector bend radii & plug clearance** (USB-C, JST, Dupont housings + heat-shrink)
   - **RF/Antenna keep-out zone** (keep metal screws, brass inserts, and thick infill clear of ESP32 PCB/ceramic antennas)
   - Wire routing paths, strain relief points, and thermal venting needs
3. **Electrical Sanity Check:** Verify logic levels (3.3V vs 5V), total current draw, power supply sizing, and polarity/reverse-voltage risks.
4. **Sourcing:** Favor common, inexpensive modules widely stocked on AliExpress using exact part numbers/names (e.g., `ESP32-C3 SuperMini`, `MAX98357A I2S amp`, `LM2596 buck converter`).
