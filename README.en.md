# Agilent / Keysight Handheld Multimeter PC Monitor

<div align="center">

**Turn handheld DMM readings into data you can watch, log and analyse**

[![Release](https://img.shields.io/github/v/release/wevachu/u12xx-multimeter-monitor?color=2563eb&label=release)](https://github.com/wevachu/u12xx-multimeter-monitor/releases)
[![License](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D4)](https://github.com/wevachu/u12xx-multimeter-monitor/releases)
[![Tests](https://img.shields.io/badge/tests-120%20passed-16a34a)](tests)
[![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

[中文](README.md) · **English**

</div>

![UI](docs/screenshot.png)

---

## Why this project

Keysight's official Handheld Meter Logger works, but it is a 400 MB installer with a fixed
light UI, no safety grading, and no ready-to-use Excel output. This project does one thing:
**move the numbers from the dial to the screen, reliably, and keep them**.

| | This project | Official Logger |
|---|---|---|
| Size | ~33 MB (onedir) | 400 MB+ |
| Startup | under 1 s | 10+ s |
| ISO 3864 safety colours | ✅ | ❌ |
| Dark theme | ✅ | ❌ |
| Excel with chart | ✅ | manual work |
| Open source | ✅ MIT | ❌ |

---

## Features

**Measure & display**
- **Secondary display** — reads the meter's second line via `FETC? @2`
- **Units follow the meter's range** — 30 Ω range shows `0.012628 Ω`, not 12.6 mΩ
  (see [docs/units.md](docs/units.md))
- **Battery level** — `SYST:BATT?`
- Auto function detection — polls `CONF?`, follows the rotary switch (function / range / unit)
- Automatic unit scaling (pF–mF, µV–kV, mΩ–MΩ, nA–kA)
- Large readout with auto-fit; secondary display (avg / max / min / relative)
- Significant digits: auto or 3–7; zero/relative base

**Log & analyse**
- Live trend chart, resets on function change
- Statistics: min / max / average / samples
- CSV logging with millisecond timestamps
- Excel export with chart and stats sheet
- High/low limit alarm (red + beep)

**Safety & usability**
- ISO 3864 / IEC 60073 colour grading — 4 voltage levels, 3 temperature thresholds
- Light/dark theme, remembered between runs
- Serial auto-negotiation (9600/19200, 8/7 bits, N/E/O)
- Reverse-bias tag for diodes

---

## Supported models

Covers the **whole U12xx handheld family** (IR-USB). Same protocol lineage, but only one model is hardware-verified:

| Series | Models | Status | Notes |
|---|---|---|---|
| **U1270** | **U1273A** | ✅ **Tested** | FW V01.95; primary + secondary display, battery, auto-range |
| U1270 | U1271A / U1272A / U1273AX | 🟡 Likely | Same family/protocol |
| **U1280** | U1281A / U1282A | ⚪ Unverified | Handheld + IR-USB |
| **U1250** | U1251A/B, U1252A/B, U1253A/B | ⚪ Unverified | Community script used U1253A |
| **U1240** | U1241A/B, U1242A/B | ⚪ Unverified | libsigrok has a parser |
| **U1230** | U1231A / U1232A / U1233A | ⚪ Unverified | libsigrok has a parser |
| **U1210** | U1211A / U1212A / U1213A | ⚪ Unverified | Clamp meters; ranges may differ |
| Benchtop | 34401A / 34461A, … | ❌ Unsupported | LAN/USB-TMC + full SCPI |

> 🟡 inferred from the same protocol, not tested. ⚪ completely unverified. Do not read "likely" as "supported".

Full matrix and test steps: [docs/compatibility.md](docs/compatibility.md).

---

## Screenshots

<table>
<tr>
<td width="50%"><b>Dark (default)</b><br/><img src="docs/screenshot.png"/></td>
<td width="50%"><b>Light</b><br/><img src="docs/screenshot-light.png"/></td>
</tr>
</table>

**Per-mode captures**

![Modes](docs/modes.png)

**Theme switching**

![Theme switching](docs/demo.gif)

**32-second demo**

[▶ Watch the video (demo.mp4)](docs/demo.mp4) — DCV → continuity (green) → temperature (yellow)

---

## Install

### Option 1 — prebuilt (recommended)

1. Download `U1270-Monitor-vX.Y.Z-win64.zip` from [Releases](https://github.com/wevachu/u12xx-multimeter-monitor/releases)
2. Extract anywhere
3. Run the exe inside the app folder

> **onedir build**: the `_internal` folder is required — do not copy the exe alone.

### Option 2 — from source

```bash
git clone https://github.com/wevachu/u12xx-multimeter-monitor.git
cd u12xx-multimeter-monitor
pip install -r requirements.txt
python src/U1270_Monitor.py
```

### Option 3 — build

```bat
build-win64.bat
build-win32.bat   :: needs a 32-bit Python
```

See [docs/build.md](docs/build.md).

### Hardware & driver

| Item | Detail |
|---|---|
| Interface | U1173A IR-USB cable (Prolific PL2303) |
| Serial | 9600 / 8-N-1 by default (Setup → MENU 4) |
| Driver | ⚠️ PL2303HXA chips require driver **3.3.2.102** |

"PL2303HXA discontinued" in Device Manager → see [docs/driver.md](docs/driver.md).
Companion software and hashes: [docs/resources.md](docs/resources.md).

---

## Quick start

```
① Plug the IR cable → ② power on the meter → ③ align the IR window (~1 cm)
        ↓
④ Launch the app → pick COM port → Connect
        ↓
⑤ Status shows "U1273A · serial · firmware"
```

---

## Safety colour rules

| Level | Colour | RAL | Voltage (DCV/ACV) | Temperature | Other |
|---|---|---|---|---|---|
| Normal | 🟢 `#31865C` | RAL 6032 | — | — | continuity <25 Ω, resistance <1 Ω, diode 0.1–0.9 V |
| Caution | 🟡 `#F3AD1E` | RAL 1003 | 48–100 V | 45–60 ℃ | diode 0.9–1.5 V |
| Danger | 🔴 `#9E3C3C` | RAL 3001 | 100–600 V | 60–70 ℃ | — |
| Critical | ⬛ `#7A1A1A` | — | >600 V (blink) | >70 ℃ | — |

Below 48 V is intentionally left uncoloured so warnings stay meaningful.

---

## Protocol

| Command | Example | Meaning |
|---|---|---|
| `*IDN?` | `Agilent Technologies,U1273A,MY54110066,V01.95` | Model / serial / firmware |
| `READ?` | `+5.24117000E+00` | Primary reading (`+9.90000000E+37` = overload) |
| `CONF?` | `"VOLT:AC +1.00000000E+03,+1.00000000E-01"` | Function + range + resolution |
| `STAT?` | `"000001000312L00000000"` | Panel status bits |
| Others | `*E` | Unsupported by V01.95 |

Firmware V01.95 cannot switch functions remotely and does not expose the secondary display.

---

## FAQ

<details><summary><b>Cannot connect</b></summary>

Check: meter on → IR aligned → COM port present → port not held by Keysight Logger.
</details>

<details><summary><b>What does OL mean?</b></summary>

Overload (`9.9E+37`). Not counted in stats, not plotted.
</details>

<details><summary><b>Secondary display?</b></summary>

`READ?` returns only the primary reading — firmware limitation.
</details>

<details><summary><b>Remote function switching?</b></summary>

Not supported on V01.95.
</details>

<details><summary><b>Long logging stops?</b></summary>

Meter auto power-off (APO, 10 min). Raise it in Setup → MENU 3.
</details>

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| "PL2303HXA discontinued" | Newer driver rejects the chip | Install 3.3.2.102 ([docs/driver.md](docs/driver.md)) |
| COM port present, connect times out | Baud/parity mismatch | App auto-negotiates; or fix in Setup → MENU 4 |
| Always reads 0 | IR misaligned / HOLD active | Re-align, check HOLD |
| Chart does not update | Auto reset after range change | Normal — see "curve reset" message |
| Excel export fails | File open in Excel | Close it |
| exe does nothing | Only the exe was copied | Copy the whole folder |

---

## Project layout

```
src/U1270_Monitor.py    tkinter UI + serial acquisition + chart + export
src/core.py             pure functions: safety grading (unit-testable)
tests/                  120 tests (safety boundaries, doc consistency)
docs/                   compatibility, build, driver, resources
build-*.bat / *.sh      one-command builds
check.bat / check.sh    local CI equivalent
NOTICE                  copyright and usage terms
```

Threading model, handshake sequence and state machine:
**[docs/architecture.md](docs/architecture.md)** (Mermaid diagrams).

Related projects, reusable protocol findings and licence notes:
**[docs/prior-art.md](docs/prior-art.md)**.

---

## Development

```bash
check.bat      # syntax + 120 tests + ruff
build-win64.bat
```

Python 3.9+ · pyserial ≥ 3.5 · openpyxl ≥ 3.1 · pytest ≥ 8 (dev).

---

## Roadmap

- [x] Auto function detection
- [x] ISO 3864 safety colours
- [x] CSV / Excel export
- [x] 120 unit + doc tests
- [ ] 32-bit build — [#7](https://github.com/wevachu/u12xx-multimeter-monitor/issues/7)
- [ ] Windows 7 verification — [#8](https://github.com/wevachu/u12xx-multimeter-monitor/issues/8)
- [ ] Linux / macOS — [#4](https://github.com/wevachu/u12xx-multimeter-monitor/issues/4)
- [ ] Model compatibility matrix — [#10](https://github.com/wevachu/u12xx-multimeter-monitor/issues/10)

---

## Contributing

Zero-friction contributions are welcome: report your model in
[Issue #10](https://github.com/wevachu/u12xx-multimeter-monitor/issues/10), add screenshots,
proofread docs, or send a PR (run `check.bat` first).

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Contributors

| Contributor | Contribution |
|---|---|
| [@wevachu](https://github.com/wevachu) | Author: UI, protocol, docs |
| [@flaviomartil](https://github.com/flaviomartil) | `core.py` split + 114 tests (#6); Win7 report (#12); feedback template (#13) |
| [@Divyanshgupta2580](https://github.com/Divyanshgupta2580) | English README proofreading (#5) |

DeepSeek provided collaborative development support (see the About dialog).

---

## Licence

**Copyright © 2026 wevachu** · <https://wevachu.com> · 1107672@qq.com

- Copyright headers are present in every source file, script and doc — please keep them
- Forks and derivatives must keep attribution
- Unauthorised commercial resale is not permitted — see [NOTICE](NOTICE)
- Code licence: [MIT](LICENSE)

## Disclaimer

For convenience only. **It does not replace the instrument's own safety limits.**
Follow the meter manual and IEC 61010.

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
