# DIY Hardware Skills

**Go from a hardware idea to a build you can print, assemble and document at home.** DIY Hardware Skills is an [Agent Plugins 1.0](https://agent-plugins.org/) plugin for GitHub Copilot. Its 13 skills help you sketch a concept, research real parts, design around them, and check and document the result.

## Quick start

**[GitHub Copilot app](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app):** Open **Customize**, select the marketplace settings beside the marketplace dropdown, and add `https://github.com/Edwin-Luijten/diy-hardware-skills`. Find **diy-hardware-skills** in **Browse** and select **Install**.

**[Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli):** Use a CLI build that supports Agent Plugins 1.0:

```sh
copilot plugin marketplace add Edwin-Luijten/diy-hardware-skills
copilot plugin install diy-hardware-skills@diy-hardware-skills
```

Open a session in your **hardware project's folder**, not the plugin checkout. Try this prompt:

> Walk me through building a printable desktop enclosure for the ESP32 board and OLED module I already own. I'm new to this. Show me one step at a time, starting with what we'll need to decide before we sketch.

[`build-guide`](skills/build-guide/SKILL.md) reads your project files when you start or return, runs the quick offline checks, shows what still needs evidence, and picks one next action. Set `Build type: electronics`, `mechanical` or `quick-print` in the brief to skip stages that don't apply. Choose beginner-friendly or concise coaching once; the preference stays in the project brief.

You don't need to copy any skill files or install any CAD or firmware tools to start a brief. Install only the tools for the work you want to do.

## How the skills fit together

| Stage | Skills | What you get |
| --- | --- | --- |
| Any stage (optional) | [`build-guide`](skills/build-guide/SKILL.md) | A progress check and one next specialist or hands-on step, with readiness checks before ordering, printing, or power-up. |
| Shape the idea | [`project-architect`](skills/project-architect/SKILL.md), optional [`concept-sketcher`](skills/concept-sketcher/SKILL.md) | A draft brief and a rough blueprint-style SVG you can revise together. |
| Check what matters | [`research-refs`](skills/research-refs/SKILL.md) | Targeted facts to inform the sketch, then datasheets and dimensions for the chosen direction. |
| Plan electronics | [`ee-esp32`](skills/ee-esp32/SKILL.md), optional [`pcb-kicad`](skills/pcb-kicad/SKILL.md) and [`firmware`](skills/firmware/SKILL.md) | Wiring and pin choices; custom PCB fabrication files or compiled firmware when needed. |
| Design and test fit | [`industrial-design`](skills/industrial-design/SKILL.md), [`cad-freecad`](skills/cad-freecad/SKILL.md), [`fit-check`](skills/fit-check/SKILL.md) | A parametric model and test coupons, with measurements fed back into CAD. |
| Prepare and document | [`print-prep`](skills/print-prep/SKILL.md), [`render-blender`](skills/render-blender/SKILL.md), [`docs-bom`](skills/docs-bom/SKILL.md) | Slicer checks, renders, an assembly guide, and a bill of materials. |

Choose a direction before completing `reference/project_brief.md`. Use `concept-sketcher` directly or skip it when a drawing won't change the decision. Handoffs live in `reference/`, including the optional `concept_sketch.svg`. Project folders are created only as needed; the plugin doesn't add placeholders.

The [project standards](skills/project-architect/reference/project-standards.md) distinguish `VERIFIED` (checked against a source), `MEASURED` (checked on a real part), `ESTIMATED`, `ASSUMED` and `UNKNOWN`. Before a final print or order, critical values must be `VERIFIED` or `MEASURED`.

## Supported software

Choose one Copilot client. Everything else below is optional and used by specific skills. Versions are **recorded macOS test versions**, not minimum requirements or guarantees for every board, model or OS. A check that can't run is reported as skipped, not passed.

| Software and official install link | Skill | What was checked |
| --- | --- | --- |
| [GitHub Copilot app](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app) | All | Marketplace steps follow GitHub's instructions; desktop installation wasn't tested here. |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli) | All | CLI 1.0.126-4 smoke-tested with `--plugin-dir` and local marketplace browsing. |
| [Python 3](https://www.python.org/downloads/) | `build-guide`, `concept-sketcher`, `research-refs`, `ee-esp32`, `firmware`, `pcb-kicad`, `print-prep`, `render-blender`, `docs-bom` | Standard-library helpers cover project status, sketch checks, source logs, pin checks (ESP32-family rules, port-name checks for other MCUs), firmware pin parity, trace width, slicer stats, image checks and docs. Each Python checker has a regression suite. |
| [FreeCAD](https://www.freecad.org/download/) | `cad-freecad`, `fit-check` | 26.3: `freecadcmd` generated and validated STEP/STL exports and made tolerance coupons. |
| [Blender](https://download.blender.org/release/) | `render-blender` | 5.2 LTS: headless rendering tested. FreeCAD and Blender scripts use the Python bundled with their apps. |
| [KiCad](https://www.kicad.org/download/) | `pcb-kicad` | 10.0.9: ERC, DRC, Gerber/drill, BOM, position CSV and STEP ran end to end on a small board. `trace_width.py` matches the KiCad 10.0 calculator source (1 A, +10 °C, 35 µm: 0.300 mm). |
| [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer/releases) | `print-prep` | 2.5.4: headless slicing, manifold check and time/weight statistics. Don't print G-code from the bundled check-only profiles. |
| [PrusaSlicer](https://www.prusa3d.com/p/prusaslicer/) | `print-prep` | Documented alternative; no bundled CLI automation or verified run. |
| [ESPHome](https://esphome.io/install/) | `firmware` | 2026.12.2 with ESP-IDF 6.1.1 compiled a minimal ESP32 example. |
| [PlatformIO Core](https://docs.piolabs.com/core/install) | `firmware` | 6.2.0 with `espressif32` 9.0.0 compiled the minimal ESP32 example using the Arduino framework. |
| [Arduino CLI](https://arduino.github.io/arduino-cli/latest/installation/) and [Espressif Arduino ESP32 core](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) | `firmware` | CLI 1.6.1 with `esp32:esp32` 4.0.0 compiled the example for ESP32 Dev Module. These firmware checks demonstrate compilation, not flashing or hardware behavior. |
| [Pillow](https://pillow.readthedocs.io/en/stable/installation/basic-installation.html) | `render-blender` | Optional for compositing labels and assembly sheets; not required by the bundled renderer. |
| [PCBWay KiCad plug-in](https://github.com/pcbway/PCBWay-Plug-in-for-Kicad) | `pcb-kicad` | Optional manual alternative; the verified fabrication export uses `kicad-cli`, not this plug-in. |

The PCB and slicing helpers use [Bash](https://www.gnu.org/software/bash/). PCB export also uses [`zip`](https://infozip.sourceforge.net/); its regression test needs `unzip`.

## Develop and verify locally

From a separate project, load the checkout with `copilot --plugin-dir "/absolute/path/to/diy-hardware-skills"` and use `/skills list` to check discovery without installing the plugin. Run workflow commands from the target project's root; resolve bundled scripts, templates and profiles relative to the installed `SKILL.md`.

From this checkout, run the bundled regression checks:

```sh
python3 skills/build-guide/tests/test_check_status.py
python3 skills/concept-sketcher/tests/test_check_sketch.py
python3 skills/research-refs/tests/test_fetch_ref.py
python3 skills/ee-esp32/tests/test_check_pins.py
python3 skills/firmware/tests/test_check_firmware_pins.py
python3 skills/docs-bom/tests/test_check_docs.py
python3 skills/render-blender/tests/test_check_images.py
bash skills/pcb-kicad/tests/test_kicad_checks.sh
bash skills/print-prep/tests/test_slice_check.sh
bash skills/cad-freecad/tests/test_validate_freecad.sh
```

Only the last test needs FreeCAD; set `FREECADCMD` if it isn't on `PATH` or at the standard macOS app location. See the [plugin manifest](plugin.json), [marketplace catalog](.github/plugin/marketplace.json) and optional [project `.gitignore`](.gitignore).

## License

[MIT](LICENSE) © 2026 Edwin Luijten.
