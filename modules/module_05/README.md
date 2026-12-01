# Phys 39 Lab: TEC Temperature Control (Module 5)

## Project purpose

A thermoelectric cooler (TEC) driven through an H-bridge heats or cools a block
whose temperature is measured with a thermistor. Module 4 characterised the
open-loop response (steady temperature vs PWM). Module 5 closes the loop with
P-only control computed in Python.

## Current working configuration (Module 5)

| Role | Path |
| --- | --- |
| Arduino sketch | `arduino/module5_p_control/module5_p_control.ino` |
| Python controller GUI | `python/module5_p_control_gui.py` (imports the serial and plotting code of `python/module4_control_gui.py`) |
| Module note | `docs/module_notes/module_05_p_control.md` |

## Hardware and pin assignments

| Function | Arduino pin or connection | Notes |
| --- | --- | --- |
| Thermistor divider | `A0` | 100 kΩ from 5 V to A0, thermistor from A0 to GND; 1000-reading average |
| H-bridge heat PWM | `9` | PWM while heating, LOW while cooling |
| H-bridge cool PWM | `10` | PWM while cooling, LOW while heating |
| Thermal switch | in series with TEC+ | hardware cut-off, opens at ≈ 70 °C (Module 4 record) |
| Software limit | sketch `TEMP_LIMIT_C = 60.0` | both PWM outputs forced to 0 above 60 °C |

## How to run the instrument

1. Upload `arduino/module5_p_control/module5_p_control.ino` (9600 baud). The
   start-up banner must show `SAFETY: software temperature limit (C): 60.00`.
2. Install Python packages: `pip install -r requirements.txt`.
3. Set `SERIAL_PORT` at the top of `python/module5_p_control_gui.py`.
4. From the repository root run `python python/module5_p_control_gui.py`.
5. Serial format, one line per second:
   `Temperature (C): 27.73, Time (s): 645.06, PWM: 120, Direction input: 1, Active PWM pin: 9, Heat/Cool: 1, Safety shutdown: 0`.
   Commands: `SET PWM <0-255> DIR HEAT|COOL`.
6. Enter Tset and Kp, press **Start P control**; **Stop P control (PWM 0)** ends the
   run. Each run is saved to `data/module_05/`.
7. Safety: PWM starts at 0; check the sign at low gain first; the GUI stops P
   control when the Arduino reports a safety shutdown; the Arduino stops the TEC
   if no command arrives for 3 s. Stop if the temperature moves the wrong way or
   oscillations grow.

Analysis (from the repository root):

```bash
python python/module5_gain_plan.py --t-set 30 --t-amb 23
python python/module5_run_summary.py data/module_05/p_<run>.csv --part droop --t-amb 23
python python/module5_run_summary.py data/module_05/p_<low>.csv data/module_05/p_<high>.csv --part highgain --t-amb 23
python python/module5_droop_plot.py
```

## Repository map

- `arduino/`: `module4_tec_control/`, `module4_tec_control_limit30_test/` (Module 4),
  `module5_p_control/` (Module 5: the Module 4 sketch plus a 3 s command timeout).
- `python/`: `module4_control_gui.py`, `part4_temp_vs_pwm.py`, `steady_state_analysis.py`
  (Module 4, same as the Lab-Module-4 repository except for the `SerialLink` locking fix
  of 17 Oct 2026); `module5_*.py` (Module 5 controller and analysis, which import the
  Module 4 GUI code and steady-state analysis).
- `docs/module_notes/`: `module_04_high_current_path.md`, `module_05_p_control.md`.
- `docs/figures/module_04/`, `docs/figures/module_05/`: figures.
- `data/module_04/`, `data/module_05/`: measured data.

## Current results

- Module 4 open-loop susceptibility: χ_h = 0.485 °C/count (heat),
  |χ_c| = 0.172 °C/count (cool) — `docs/module_notes/module_04_high_current_path.md`.
- Module 5 (14 and 17 Oct 2026, Tset 30 °C): the sign test passed in both directions.
  Droop fell from 6.5 °C at Kp = 0.5 to 0.54 °C at Kp = 32 PWM/°C. The small-gain
  reruns (Kp 0.5, 1) match e0/(1+L) within 1.4 %, and within 0.02 °C once integer PWM
  is included. The 14 Oct Kp 2–32 runs are 5–16 % above, traced to runs started
  before the block and heat sink had returned to room temperature. Kp = 32 overshot
  by 2.70 °C and rang; Kp = 16 overshot by only 0.17 °C; Kp ≤ 8 did not — `docs/module_notes/module_05_p_control.md`.

## AI use note

See the AI use note in `docs/module_notes/module_05_p_control.md`.

## Known problems and next steps

- `SerialLink` delayed commands by 0–3 s in all Module 5 runs; fixed on 17 Oct 2026
  (only writes are locked now). Check on the apparatus that `pwm_arduino` follows
  `pwm_cmd` within one reading.
- Module 6: repeat Kp = 32 with the fix (expect less overshoot if the delay
  explanation is right), and wait at least 15 min after heating runs before a
  new run (heat-sink recovery).
- A3 (due 21 Oct): Questions 1 and the P part of 2 are drafted in
  `docs/assessments/a3_feedback_model.md`; PI runs, downward steps and the two-lump
  simulation are still needed.
