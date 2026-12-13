# Agilent / Keysight U1270 Series Multimeter PC Monitor

[![Release](https://img.shields.io/github/v/release/wevachu/u1270-multimeter-monitor?color=blue)](https://github.com/wevachu/u1270-multimeter-monitor/releases)
[![Stars](https://img.shields.io/github/stars/wevachu/u1270-multimeter-monitor?color=yellow)](https://github.com/wevachu/u1270-multimeter-monitor/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

English · [中文](README.md)

> A lightweight, open-source Windows data logger for **Agilent / Keysight U1270 series** handheld
> digital multimeters. Live readings, trend chart, statistics, CSV logging, Excel export, and
> **ISO 3864** safety colouring for voltage and temperature.

**Author**: wevachu · **Co-developed with**: DeepSeek · **Website**: https://wevachu.com

---

## Supported models

| Model | Status | Notes |
|---|---|---|
| **Keysight U1273A** | ✅ Tested | Firmware V01.95, author's own unit |
| **Agilent U1272A** | 🟡 Likely works | Same family/protocol, awaiting field report |
| **Agilent U1271A** | 🟡 Likely works | Same family/protocol |
| **Keysight U1273AX** | 🟡 Likely works | Same family/protocol |
| U1230 / U1240 / U1250 / U1280 series | ⚪ Unverified | Same IR-USB interface, command set may differ |
| Benchtop DMMs (34401A, 34461A, …) | ❌ Unsupported | LAN/USB-TMC + full SCPI, different protocol |

See [docs/compatibility.md](docs/compatibility.md) for the full matrix and how to report your model.

## Features

- **Auto function detection** — polls `CONF?` and follows the rotary switch (function, range, unit)
- **Live readings & trend chart** — automatic unit scaling (pF–mF, µV–kV, mΩ–MΩ)
- **Safety colour coding** per **ISO 3864-4 / IEC 60073**
  - Voltage: ≤48 V default, 48–100 V yellow, 100–600 V red, >600 V dark red + blink
  - Temperature: 45 / 60 / 70 °C burn-threshold warnings
  - Continuity <25 Ω, resistance <1 Ω, normal diode drop → green
- **Logging** — CSV with millisecond timestamps, Excel export with chart and stats sheet
- **Extras** — light/dark theme, significant-digit control, serial auto-negotiation, reverse-bias tag

## Screenshots

**Dark theme (default)**

![Dark UI](docs/screenshot.png)

**Light theme**

![Light UI](docs/screenshot-light.png)

**Theme switching**

![Theme switching](docs/demo.gif)

![ISO 3864 palette](docs/safety-colors.png)

## Quick start

### Option 1 — prebuilt binary (recommended)

Download `U1270-Monitor-vX.Y.Z-win64.zip` from
[Releases](https://github.com/wevachu/u1270-multimeter-monitor/releases) and run the exe
inside the extracted folder.

> This is an **onedir** build: the `_internal` folder is required, do not copy the exe alone.

### Option 2 — from source

```bash
pip install -r requirements.txt
python src/U1270_Monitor.py
```

### Option 3 — build your own

See [docs/build.md](docs/build.md) (includes the **32-bit** build).

```bash
pip install pyinstaller
pyinstaller --noconfirm --onedir --windowed --name U1270_Monitor src/U1270_Monitor.py
```

> ⚠️ Use `--onedir`. `--onefile` fails on some machines with
> `Could not create temporary directory`.

## Hardware & driver

| Item | Detail |
|---|---|
| Interface | U1173A IR-USB cable (Prolific PL2303 inside) |
| Serial settings | 9600 / 8 data bits / no parity / 1 stop bit (configurable in Setup → MENU 4) |
| Driver | ⚠️ **PL2303HXA chips require driver 3.3.2.102**; newer drivers reject them |

If Device Manager shows "PL2303HXA discontinued" with no COM port, see
[docs/driver.md](docs/driver.md).

Download links, SHA-256 hashes and caveats for the companion software
(Keysight Logger, driver, firmware updater) are in [docs/resources.md](docs/resources.md).

## Usage

1. Plug in the IR cable, power on the meter, align the IR window (~1 cm)
2. Launch the app → pick the COM port → **Connect**
3. Rotate the dial — the app follows the function automatically
4. Click **Start logging** (CSV) or **Export Excel**

## FAQ

**"No response from meter"?** Check: meter powered on → IR aligned → COM port present →
not held by another app (Keysight Meter Logger).

**Why `OL`?** Overload (meter returns `9.9E+37`). It is excluded from statistics and the chart.

**Why no secondary display?** `READ?` only returns the primary reading.

**Can it switch functions remotely?** Not with firmware V01.95; full SCPI requires 4.02+.

**Why can't it coexist with Keysight's official software?** The COM port is exclusive.

## Protocol (measured)

| Command | Example response | Meaning |
|---|---|---|
| `*IDN?` | `Agilent Technologies,U1273A,MY54110066,V01.95` | Model / serial / firmware |
| `READ?` | `+5.24117000E+00` | Primary reading (`+9.90000000E+37` = overload) |
| `CONF?` | `"VOLT:AC +1.00000000E+03,+1.00000000E-01"` | Function + range + resolution |
| `STAT?` | `"000001000312L00000000"` | Panel status bits (not fully decoded) |
| Others (`FUNC?`, `MEAS?`, `CONF:...`) | `*E` | Unsupported by this firmware |

## Roadmap

- [ ] 32-bit (x86) build — Issue #7
- [ ] Windows 7 verification — Issue #8
- [ ] Linux / macOS support — Issue #4
- [ ] Model compatibility matrix — Issue #10
- [ ] Full SCPI for firmware 4.02+
- [ ] Long-run logging with hourly rotation
- [ ] Enable GitHub Actions (account-level restriction under review; use `check.bat` locally meanwhile)

## Contributing

Contributions of any size are welcome — even "I tested it on my meter" is valuable.

- Report your model in [Issue #10](https://github.com/wevachu/u1270-multimeter-monitor/issues/10)
- Add screenshots under `docs/`
- Proofread the docs
- Code: see [CONTRIBUTING.md](CONTRIBUTING.md)

## Contributors

| Contributor | Contribution |
|---|---|
| [@Divyanshgupta2580](https://github.com/Divyanshgupta2580) | English README proofreading (PR #5) |
| [@flaviomartil](https://github.com/flaviomartil) | Extracted `core.py`, added 114 unit tests (PR #6) |

## License

[MIT](LICENSE)

## Disclaimer

This tool is for convenience only and **must not replace the instrument's own safety limits**.
High-voltage measurement is hazardous; follow the meter's manual and IEC 61010.

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
