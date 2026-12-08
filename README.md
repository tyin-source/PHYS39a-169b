# PHYS 39a/169b (Fall 2026): instrument, control, and thermal transport

Tianren Yin, Team TEC 10 (single-person team).

One repository for the whole course. **The root is the Module 8 project** (the Angstrom
method), which also holds the final thermal-transport analysis (C6/F1); Modules 1–7 are in
`modules/`, copied unchanged from their own repositories (only git-tracked files; the
`.venv/` virtual environment committed in the Module 3 repository was left out).

| Folder | Module | Source repository @ commit |
| --- | --- | --- |
| `modules/module_01/` | 1: First contact with the instrument (ADC, averaging, PWM) | `tyin-source/Lab_Module_1` @ `db507a35d8487f2fbd105eca1f776bb9a4f00eeb` |
| `modules/module_02/` | 2: First real instrument pieces (thermistor divider, H-bridge) | `tyin-source/Lab_Module_2` @ `b1bcc577fa4d2961792ceafb106520e31a2283f3` |
| `modules/module_03/` | 3: Manual TEC heat/cool and first Python GUI | `tyin-source/Lab_Module_3` @ `2bafbc0d89dbc87286fc5c5308e6f2432a226799` |
| `modules/module_04/` | 4: Open-loop TEC calibration and software safety | `tyin-source/Lab-Module-4` @ `0ce6ef57ef02c546cb11b5181ce4d759a5218ff4` |
| `modules/module_05/` | 5: P-only temperature control | `tyin-source/Lab_Module_5` @ `8488b4c9b7bcd05cb3d26a557688f4841ab9e01a` |
| `modules/module_06/` | 6: P/PI control, lumped model, simulation | `tyin-source/Lab_Module_6` @ `38c4fcc97b715534dd83a20445cbab2f3592f9ec` |
| `modules/module_07/` | 7: Rod instrument and stationary fin | `tyin-source/Lab_Module_7` @ `891a53fb3bae6e3a20a1ac5c1d90ebe4578c4623` |
| `.` (root) | 8: Angstrom method (Parts I and II), final analysis | `tyin-source/Lab_Module_8` @ `e7681c0434f834ea21ce4a8db942018121bb22d2`, plus the final changes in this repository |

Each module folder keeps its own README with its commands, run from inside that folder.

**Hardware assumptions (Modules 4–8 setup).** Arduino Uno; six NTC thermistors (TDK
B57861S0104F040, 100 kΩ at 25 °C, B = 4540 K) in 100 kΩ dividers on A0–A5 (A0 in the TEC base,
A1–A5 = rod T1–T5); BTS7960 H-bridge driven from pins 9 (heat) and 10 (cool); Laird
CP14-127-045 TEC with a normally closed thermal switch (about 70 °C) in series; 12 V supply with
a 10 A limit; liquid heat exchanger (pump and fans) under the TEC, foam insulation around it;
6061-T6 rod, d = 12.70 mm, standing vertically on the TEC, rod thermistors in holes 1, 3, 5, 6, 7
(x = 0, 2.4, 5.0, 7.6, 10.2 cm, ±1.3 mm). The record format is in `data/module_08/README.md`.

**Dependencies.** Python 3.13 with the pinned versions in `requirements.txt` (numpy, scipy,
matplotlib, pyserial, PySide6, pyqtgraph), with which a fresh clone reproduced every analysis
output and figure byte for byte; Arduino IDE for the sketch; to rebuild the PDFs, pandoc and XeLaTeX
(TeX Live with the `metropolis` beamer theme and `revtex4-2`) and the DejaVu fonts.

**Final deliverables (F1).**

| What | Path |
| --- | --- |
| Final written analysis (source) | `docs/assessments/final_thermal_transport_analysis.md` |
| Final written analysis (PDF) | `docs/assessments/F1_Yin_writeup.pdf` |
| Slides (source / PDF) | `docs/assessments/f1_slides/F1_slides.tex` / `docs/assessments/F1_Yin_slides.pdf` |
| Final parameter table, error budget | `data/module_08/analysis/final_parameters.csv`, `final_mc_budget.csv` |
| Reproduce every number and figure | commands in the write-up, Section 9, and in "How to run" below |

`F1_Yin_writeup.pdf` and `F1_Yin_slides.pdf` are the submitted files. They are byte-identical copies
of the build outputs `final_thermal_transport_analysis.pdf` and `f1_slides/F1_slides.pdf`, made by
`tools/finalize_f1.py`, which also fills in the cited commit. That commit, `499d320`, is tagged
`f1-frozen-analysis` (final analysis completed).

---

## Module 8: The Angstrom Method (repository root)

Module 8 drives the base of the aluminum rod with a sinusoidal TEC temperature and
records the TEC and five rod thermistors. The oscillation shrinks and lags along the
rod; its amplitude decay and phase lag separate axial diffusion ($\kappa$) from side
heat loss ($\nu$). This repository extends the Module 7 rod instrument
(`tyin-source/Lab_Module_7`), which stays unchanged as the working checkpoint.

## Contents

| Path | What it is |
| --- | --- |
| `arduino/module_08_angstrom_controller/module_08_angstrom_controller.ino` | Six-thermistor acquisition plus the drive: sinusoidal setpoint, raw sinusoidal PWM, feedforward, P, and PI, all computed on the Arduino; 18-field `DATA` record; `EVENT` line at every transition; TEC and rod-base (T1) safety limits; 3 s heartbeat timeout |
| `python/module_08_angstrom_gui.py` | Sends settings, START/STOP, and the heartbeat; live display of all six temperatures, setpoint, mode, and PWM; raw CSV and metadata file per run |
| `python/module_08_autorun.py` | One-command run: port detection, GUI, schedule start, analysis afterwards |
| `python/module_08_schedule.py`, `schedules/` | Automatic schedule: the GUI runs the rows of a schedule CSV in order, ends each segment once the live settling test passes and the requested cycles are recorded, and writes the segments to `data/module_08/intervals_auto_<kind>.csv` (see `schedules/README.md`) |
| `python/module_08_common.py` | Record fields, sensor map, rod geometry, raw-CSV reader |
| `python/module_08_gui_selftest.py` | Off-screen test of the GUI against a simulated Arduino |
| `tests/firmware_host/` | Compiles the sketch on a computer with a stand-in Arduino core and tests it against a simulated TEC and rod |
| `python/analysis/angstrom_lib.py` | Shared analysis: common time fit, settling test, spatial fits, $\kappa$ and $\nu$, finite-rod and Biot checks, mean-profile fit, predictions, characteristic lengths |
| `python/analysis/module_08_control_fit.py` | S18.3–S18.8: TEC and T1 fits against the PWM or setpoint; lag, residual amplitude, amplitude ratio, mean and RMS tracking error, saturation; effective $\tau$ and $\chi$ with the rod mounted |
| `python/analysis/module_08_angstrom_fit.py` | S18.9–S18.10 and Stage 6: settling, per-sensor fits, $q$, $q'$, $\kappa$, $\nu$, model checks, mean profile, theory overlay, frequency consistency, characteristic-length plot |
| `python/analysis/module_08_final_analysis.py` | Part II (C6/F1): Monte Carlo propagation (positions common to all periods, $L$, $d$, $\rho$, $c$, fit uncertainties) to $\kappa$, $\nu$, $k$, $h$; error budget; stationary vs periodic, $mL$, finite-length and transverse-Biot checks with the final parameters |
| `docs/assessments/final_thermal_transport_analysis.md` | Final thermal-transport analysis (C6/F1 write-up); PDF built by `tools/make_final_pdf.py`; slides in `docs/assessments/f1_slides/` |
| `data/history/` | Source files from Modules 4–7 behind the F1 instrument-history figure (copies; provenance and commits in its README) |
| `python/analysis/module_08_analysis_selftest.py` | Runs both analysis scripts on synthetic data with known parameters |
| `data/module_08/intervals_*.csv` | The analysis intervals (file, step, times) behind each result and figure |
| `data/module_08/` | Raw runs; the record format is in its README |
| `docs/module_notes/module_08_angstrom.md` | Parameters carried forward, sensor map, safety limits, S18 evidence table, predictions, run log |
| `docs/module_notes/module_08_modeling_app.md` | Formative modeling-app note |
| `docs/figures/module_08/` | Figures |

## How the drive works

Every ~1 s the Arduino averages the six thermistors, checks the safety limits, updates
the drive, applies the PWM, and prints one record. The phase advances by
$2\pi\,\Delta t/P$, so a period change during a run continues the waveform without a
jump. With $T_\mathrm{set}=T_a+T_b\sin\phi$:

| Mode | Command $u$ (signed PWM, cooling negative) | Used in |
| --- | --- | --- |
| `MANUAL` | constant | baselines |
| `PWM_SINE` | $u_a + u_b\sin\phi$ ($u_a=0$ zero-centered, $u_a>u_b$ positive-only), no cooling compensation | S18.3, S18.4 |
| `FF` | $(T_\mathrm{set}-T_\mathrm{room})/\chi_H$ | S18.5, S18.6 |
| `P` | $K_p e$, $e=T_\mathrm{set}-T_\mathrm{TEC}$ | S18.7 |
| `PI` | $K_p e + K_i q$, $q=\sum e\,\Delta t$, conditional-integration anti-windup | S18.7 onward |

In `FF`, `P`, and `PI` a negative command is multiplied by $r=\chi_H/\chi_C$ (static
compensation of the weaker cooling), then clamped to $\pm u_\max$. The GUI sends `HB`
after every record it receives. If it stops (GUI frozen, USB unplugged), the Arduino
ends the run after 3 s. The GUI sends settings one every 60 ms (a burst would
overflow the Uno's 63-byte serial receive buffer and lose characters) and checks
every setting against the Arduino's echo. The course limits are in the sketch: rod-base T1 at or below
56 °C, TEC 60 °C, forcing period at least 100 s, requested setpoint 10–56 °C. Verify
the T1 limit before the first run (`docs/module_notes/module_08_angstrom.md`, section 3).

## How to run

```bash
pip install -r requirements.txt
python python/module_08_gui_selftest.py          # GUI check, no hardware needed
python python/module_08_angstrom_gui.py          # set SERIAL_PORT at the top first
```

Upload the sketch with the Arduino IDE and close the Serial Monitor before starting the
GUI. The serial speed is now 115200 baud.

Automatic data collection, one command (finds the port, opens the GUI, starts the
schedule, runs the analysis afterwards):

```bash
python python/module_08_autorun.py schedules/s18_3_4_raw_pwm.csv
```

Or in the GUI: "Load schedule..." → a file in `schedules/` → "Start schedule". Each completed segment is added to
`data/module_08/intervals_auto_<kind>.csv`, which the analysis scripts read directly.
Stay with the apparatus while a schedule runs.

Analysis (list the intervals in `data/module_08/intervals_control.csv` and
`intervals_production.csv`, or give one run and step on the command line):

```bash
python python/analysis/module_08_analysis_selftest.py     # check on synthetic data
python python/analysis/module_08_control_fit.py --intervals data/module_08/intervals_control.csv --name s18_3_7   # Table I and A5 Fig. 1(a)
python python/analysis/module_08_angstrom_fit.py --intervals data/module_08/intervals_production.csv --name production   # room baseline per interval (column baseline)
python python/analysis/module_08_angstrom_fit.py data/module_08/<run>.csv --step 7 --settle --room 22.0
python python/analysis/module_08_simulation.py           # TEC-rod model: S18.3/S18.4 tables, P/PI simulation
python python/analysis/module_08_simulation.py rod p300 --independent  # integrated theory-experiment-simulation comparison
node tools/course_simulator_driver.js data/module_08/course_simulator  # course six-sensor simulator, headless
node tools/course_simulator_lumped.js data/module_08/course_simulator  # its one-lump mode: S18.3, S18.4
node tools/course_simulator_screens.js <figure folder> data/module_08/course_simulator/ui_csv  # page screenshots (not kept in the repo) + page CSVs
python python/analysis/module_08_course_sim.py   # course simulator vs measurement vs our model
python python/analysis/course_simulator_replica.py   # Python replica of the course simulator: all cases, figures, check, comparison (no browser, ~1.5 min)
python tools/gui_replay_screens.py docs/figures/module_08/evidence_replay   # GUI views rebuilt from the saved runs (marked REPLAY)
python tools/make_a5_figures.py     # A5 figure groups (docs/figures/module_08/a5/)
python tools/make_a5_pdf.py         # A5 markdown source -> docs/assessments/a5_angstrom.pdf
(cd docs/assessments/a5_latex && pdflatex A5_Yin.tex && pdflatex A5_Yin.tex)   # submitted A5 (REVTeX)
python python/analysis/module_08_final_analysis.py   # Part II: k, h, Monte Carlo uncertainty, checks (~75 s, seed 39)
python tools/make_history_figure.py   # F1 figure: Modules 4-7 (data/history/, copied from those repositories)
python tools/make_final_figures.py    # F1 figures: instrument chain, labelled photo, production record
python tools/make_final_pdf.py       # F1 write-up PDF from docs/assessments/final_thermal_transport_analysis.md
(cd docs/assessments/f1_slides && xelatex F1_slides.tex && xelatex F1_slides.tex)   # F1 slides
python tools/finalize_f1.py --repo <repository URL> --commit <frozen full hash>   # fill in the frozen commit, build F1_Yin_writeup.pdf and F1_Yin_slides.pdf
python tools/make_a5_pdf.py         # A5 LaTeX + PDF from docs/assessments/a5_angstrom_derivation_plan.md (pandoc + XeLaTeX)
```

Figures go to `docs/figures/module_08/`, tables to `data/module_08/analysis/`.

One caution from the self-test: $\nu=\kappa(q^2-q'^2)$ is a small difference of two
large numbers. A finite-tip correction of 1–3 % in amplitude at the farthest
sensor (300–500 s with the 0–10.2 cm layout) moves the semi-infinite $\nu$ by
25–35 %, while $\kappa$ barely changes. The Angstrom script therefore also fits the
finite insulated-tip rod and, with `--model auto` (default), uses that fit for any
interval where the tip correction exceeds the measurement uncertainty. Each interval
reports which model it used.

Firmware logic test (optional, needs a C++ compiler):

```bash
g++ -std=c++17 -O2 -o fw_test tests/firmware_host/firmware_host_test.cpp && ./fw_test
```
