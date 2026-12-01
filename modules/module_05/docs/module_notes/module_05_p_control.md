# Module 5: P-Only Temperature Control

Handout: <https://sethfraden.github.io/Phys39F26-course/labs/lab-05/>

Python closes the feedback loop. For every averaged temperature $T$ it calculates

$$
e = T_{\mathrm{set}} - T, \qquad u = K_p e ,
$$

sends HEAT when $u \ge 0$ and COOL when $u < 0$, and sends the PWM magnitude
$P = |u|$, rounded and clamped to 0–255. The Arduino applies the command and
keeps its independent 60 °C software limit.

> **Status (17 Oct 2026):** Parts 1–6 are complete, with runs on 14 and 17 Oct 2026.
> No numbers in the measurement tables come from a simulation.

## Files and settings

| Item | Value |
| --- | --- |
| Arduino sketch | `arduino/module5_p_control/module5_p_control.ino` (9600 baud). This is the Module 4 sketch (same pins, thermistor constants, 1000-reading average, latched 60 °C limit, and serial format). The only addition is a 3 s command timeout. |
| Python controller (GUI) | `python/module5_p_control_gui.py` (set `SERIAL_PORT` at the top). It imports the serial link, reader thread, line parser, and plot settings from the Module 4 GUI `python/module4_control_gui.py`; only the P-control mode and the run files are new. `SerialLink` was fixed on 17 Oct 2026 (after all Module 5 runs) because it delayed commands by 0–3 s (Part 6). |
| Control law | `p_control()` in `python/module5_p_control_gui.py`: **line 94** `e = t_set - temperature`, **line 95** `u = kp * e`; lines 99–102 convert $u$ to direction and clamped PWM |
| Module 4 susceptibility | `data/module_04/part4_steady_state.csv`, fitted by `python/module5_common.py` (same fits as `python/part4_temp_vs_pwm.py`) |
| Gain plan | `python/module5_gain_plan.py` |
| Module 4 analysis reused | `python/steady_state_analysis.py` (Module 4 Part 3): its steady-state rule (last 60 s, drift ≤ 2 × noise) and exponential time-constant fit are imported by the run summary |
| Run summary, transient, strip charts | `python/module5_run_summary.py` → `data/module_05/p_runs_summary.csv`, `docs/figures/module_05/<run>.png`, `docs/figures/module_05/transient_overlay_<part>.png` |
| Droop plots | `python/module5_droop_plot.py` → `docs/figures/module_05/droop_vs_kp.png`, `fractional_droop_vs_L.png` |
| Raw data | one CSV per P-control run: `data/module_05/p_<date-time>_Tset<T>_Kp<Kp>.csv` |
| Serial port | `/dev/cu.usbmodem1101` (Mac, 14 Oct), `COM5` (Windows, 17 Oct) |
| Power-supply voltage / current limit | Module 4 setting: 12 V / 10 A. Today: 12 V / 10 A (set by instructor) |
| Thermal switch | opens at ≈ 70 °C (Module 4 high-current-path record) |

### How the controller works

1. The Arduino averages 1000 raw thermistor readings (about 1 s) and converts the
   average to temperature. It prints one line per average.
2. On each line, while P control is on, the GUI runs `p_control(Tset, T, Kp)`:
   $e = T_{\mathrm{set}} - T$, $u = K_p e$, direction from the sign of $u$,
   $P = \mathrm{round}(|u|)$, clamped to 0–255.
3. The GUI sends `SET PWM <P> DIR HEAT|COOL`.
4. The GUI plots temperature with the setpoint, PWM (red = heat, blue = cool), and error.
   It also writes the run CSV.

$K_p$ and $T_{\mathrm{set}}$ are locked while a run is on, so each run has one
fixed $K_p$. There is no feed-forward, gain scheduling, adaptive gain, integral term,
or derivative term. The safety constraints are not part of the control law:

- The PWM magnitude is clamped to 0–255.
- If the Arduino reports `Safety shutdown: 1`, the GUI stops P control, sends
  `SET PWM 0 DIR HEAT`, and waits for you to start a new run.
- **Stop P control (PWM 0)** and closing the window both send PWM 0.
- **Command timeout (Arduino):** if no command arrives for 3 s while PWM > 0,
  the Arduino sets both PWM outputs to 0 and prints `SAFETY: no command ...`.
  This covers a Python crash, a frozen GUI, or an unplugged cable. The GUI sends
  a command after every reading in both modes; manual mode re-sends the slider value.

Run CSV columns: `time_s, temperature_C, setpoint_C, Kp, error_C, u, pwm_cmd,
dir_cmd, saturated, pwm_arduino, heat_cool, safety_shutdown, control_on`.

- `pwm_cmd` and `dir_cmd` are what Python sent after that temperature.
- `pwm_arduino` and `heat_cool` are what the Arduino reported applying when it
  printed the line, so they lag one line behind.
- **Transient trace:** each file starts with up to 30 s of baseline readings from
  before *Start* (`control_on = 0`). Every reading while P control is on follows
  (`control_on = 1`). The file therefore holds the whole step response: start
  temperature, rise, any overshoot and ringing, and the settled value.

## Safety boundary (check before every session)

| Item | Checked? |
| --- | --- |
| Module 4 software temperature limit present: start-up line shows `SAFETY: software temperature limit (C): 60.00` | ☑ |
| Software limit re-tested (set 30 °C, warm thermistor, see `Safety shutdown: 1`, set back to 60 °C) | ☑ |
| Command timeout: start-up line shows `SAFETY: command timeout (s): 3.0`; with PWM > 0, closing the GUI stops the TEC within about 3 s | ☑ |
| PWM starts at zero | ☑ |
| GUI shows plausible temperature (close to room temperature) | ☑ |
| Heat and cool have the correct sign (Part 2 sign test) | ☑ |
| Power-supply current limit set by instructor | ☑ |
| First setpoint between 30 °C and 35 °C (or instructor-approved) | ☑ (30 °C; the 18 °C cooling sign test is required by the handout) |

Stop immediately if temperature moves the wrong way, the GUI freezes, PWM
saturates unexpectedly, or oscillations grow.

## Before class

**Module 4 susceptibility.** From the steady-state data in `data/module_04/part4_steady_state.csv`:

| Direction | Slope $dT/dP$ | Magnitude used in $L$ |
| --- | --- | --- |
| Heating | $\chi_{T,h} = +0.485$ °C/count | 0.485 °C/count |
| Cooling | $\chi_{T,c} = -0.172$ °C/count | $\lvert\chi_{T,c}\rvert = 0.172$ °C/count |

Heating is about 2.8× stronger than cooling, so $L$ must use the slope for the
direction being driven.

**Convention.** Positive $u$ selects HEAT, negative $u$ selects COOL, and the
Arduino receives $P = |u|$.

**Preliminary setpoint.** $T_{\mathrm{set}} = 30$ °C. With $T_{\mathrm{amb}} \approx 23$ °C
(Module 4 PWM-0 steady temperature 23.48 °C; room 22.58 °C on 9/30),
$e_0 = T_{\mathrm{set}} - T_{\mathrm{amb}} \approx +7$ °C. Measure today's
$T_{\mathrm{amb}}$ = 22.68 °C before the first run (14 Oct 2026).

## Pre-class questions

1. **If $T_{\mathrm{set}} = 30$ °C and $T = 25$ °C, should the TEC heat or cool?**

   **Heat.**

   $e = T_{\mathrm{set}} - T = 30\ ^\circ\mathrm{C} - 25\ ^\circ\mathrm{C} = +5\ ^\circ\mathrm{C}$

   Positive error means positive $u$. The convention is that positive $u$
   selects heating. The block is below the setpoint, so the TEC should heat.

2. **If $u$ is measured in PWM counts and $e$ is measured in °C, what are the units of $K_p$?**

   $u = K_p e \quad\Rightarrow\quad K_p = \frac{u}{e}$

   Since $u$ is in PWM counts and $e$ is in °C,
   $[K_p] = \text{PWM counts}/^\circ\mathrm{C}$, or simply **PWM/°C**.

3. **Why does proportional control require a nonzero error to produce a nonzero output?**

   Because the control output is proportional to the error, $u = K_p e$. If
   $e = 0$, then $u = 0$. But at a nonambient setpoint, the block still
   exchanges heat with the room, so the TEC must supply nonzero heating or
   cooling to hold temperature. That nonzero output requires a nonzero error,
   which appears as steady-state **droop**.

4. **What experimental symptoms might indicate that $K_p$ is too large?**

   - sustained oscillations or ringing
   - growing oscillation amplitude
   - overshoot and repeated cycling around the setpoint
   - PWM saturating frequently
   - failure to settle to a steady temperature
   - noisy or overly aggressive PWM changes

   In short: the system may become unstable or oscillatory instead of settling smoothly.

## Part 1: Implement P-only control

The P-only mode is in `python/module5_p_control_gui.py`. It is built on the Module 4
GUI and imports its serial link, reader thread, and line parser (the serial link
was later fixed, see Part 6). The
Arduino side is `arduino/module5_p_control/module5_p_control.ino`, which is the
Module 4 sketch plus a 3 s command timeout. The Arduino measures temperature,
parses commands, drives the H-bridge, and keeps the independent 60 °C limit. It
calculates no control law.

Where each handout requirement is implemented:

| # | Requirement | Where | How |
| ---: | --- | --- | --- |
| 1 | Use temperature only after averaging about 1000 raw thermistor readings and converting the average | sketch `takeSample()` (`ADC_SAMPLES = 1000`, line 36) and `adcToTemperatureC()` | sums 1000 ADC readings (1 ms apart), converts the **average** to temperature (Beta equation), prints one line per average. Python acts once per line: `on_line()`, line 411 |
| 2 | $e = T_{\mathrm{set}} - T$ | `p_control()`, **line 94** | `e = t_set - temperature` |
| 3 | $u = K_p e$ | `p_control()`, **line 95** | `u = kp * e` |
| 4 | Sign of $u$ → heat/cool | line 99 | `direction = "HEAT" if u >= 0 else "COOL"` |
| 5 | $P = \lvert u\rvert$ as an integer | line 100 | `pwm = int(abs(u) + 0.5)` (rounded) |
| 6 | Clamp $P$ to 0–255 | lines 101–102 | `saturated = pwm > PWM_MAX`; `pwm = min(pwm, PWM_MAX)` |
| 7 | Send direction and PWM magnitude | line 438 | `SET PWM <P> DIR HEAT\|COOL` after every reading |
| 8 | Plot temperature, PWM, direction, setpoint, error | `update_plots()`, lines 508–516 | T (black) with Tset (green dashed); PWM red = HEAT, blue = COOL; error panel |

**Check for unrequested features (AI-generated code).** I checked that:

- $K_p$ is one fixed value per run. It is read once at *Start* (line 343), and the
  $K_p$ and $T_{\mathrm{set}}$ boxes are locked until *Stop* (line 364).
- The only control calculation is lines 94–95. There is no feed-forward, gain
  scheduling, adaptive or variable gain, integral, or derivative term.
  (`schedule_send()` is only the Module 4 slider debounce for manual mode.)
- The remaining code consists of safety constraints, not additions to the control
  law: the 0–255 clamp, PWM 0 on *Stop* or window close, and stopping P control
  when the Arduino reports `Safety shutdown: 1`. The Arduino adds its 60 °C limit
  and 3 s command timeout.

Check of `p_control(Tset, T, Kp)` (the function itself, no hardware):

| $T_{\mathrm{set}}$ (°C) | $T$ (°C) | $K_p$ (PWM/°C) | $e$ (°C) | $u$ | Sent | Saturated |
| ---: | ---: | ---: | ---: | ---: | --- | --- |
| 30 | 25 | 0.5 | +5 | +2.5 | PWM 3 HEAT | no |
| 30 | 25 | 1 | +5 | +5 | PWM 5 HEAT | no |
| 18 | 23 | 1 | −5 | −5 | PWM 5 COOL | no |
| 30 | 29.6 | 1 | +0.4 | +0.4 | PWM 0 (rounds to 0) | no |
| 30 | 30.2 | 0.5 | −0.2 | −0.1 | PWM 0 | no |
| 30 | 23 | 40 | +7 | +280 | PWM 255 HEAT | yes |

On the apparatus (before Part 2):

| Check | Result |
| --- | --- |
| Sketch uploaded; start-up shows `SAFETY: software temperature limit (C): 60.00` and `SAFETY: command timeout (s): 3.0` | ☑ (terminal logs, 14 and 17 Oct) |
| `SERIAL_PORT` set; GUI shows a plausible room temperature, PWM 0 | ☑ (22.7 °C and 22.0 °C, PWM 0) |
| Start P control at $K_p$ = 0.5, $T_{\mathrm{set}}$ = 30 °C: terminal shows $e$, $u$, and the sent PWM; red PWM trace; run CSV created in `data/module_05/` | ☑ (`p_20261014-105821_Tset30.0_Kp0.5.csv`) |
| *Stop P control (PWM 0)* returns the Arduino PWM to 0 | ☑ (next reading shows `PWM: 0`) |

## Part 2: Sign test at low gain

"Small" gain means small dimensionless loop gain $L = K_p\lvert\chi_T\rvert \ll 1$,
not a small number for $K_p$ itself. $K_p$ has units of PWM/°C, so it has to be
compared with $1/\lvert\chi_T\rvert$: 2.1 PWM/°C for heating and 5.8 PWM/°C for cooling.

Planned sign-test runs:

| Setpoint | $e_0$ (if $T_{\mathrm{amb}} = 23$ °C) | $K_p$ (PWM/°C) | $L$ | Predicted $P_0$ | Expected direction |
| --- | ---: | ---: | ---: | ---: | --- |
| 30 °C (above room) | +7 °C | 0.5 | 0.24 | 3.5 → PWM 4 | HEAT (red) |
| 18 °C (below room) | −5 °C | 1 | 0.17 | 5 | COOL (blue) |

Note on integer PWM: the Arduino accepts whole counts, so at very low gain
$P$ is rounded. For example, $K_p = 0.5$ near the end of a heating run gives
$u \approx 2.8$, which is sent as PWM 3. For $|u| < 0.5$ nothing is sent.

Results:

| Setpoint (°C) | $T_{\mathrm{amb}}$ (°C) | $K_p$ | Sign of $e$ | Direction sent | PWM trace colour | Temperature moved toward setpoint? | Run file |
| ---: | ---: | ---: | --- | --- | --- | --- | --- |
| 30.0 | 22.7 | 0.5 | + | HEAT (PWM 4 → 3) | red | yes: 22.67 → 23.69 °C in ~95 s | `p_20261014-105821_Tset30.0_Kp0.5.csv` |
| 18.0 | 22.68 | 0.5 | − | COOL (PWM 2) | blue | yes: 22.68 → 22.31 °C in ~135 s, below $T_{\mathrm{amb}}$ | `p_20261014-110522_Tset18.0_Kp0.5.csv` |
| 18.0 | 22.68 | 1 | − | COOL (PWM 4) | blue | yes: 22.35 → 21.96 °C in ~70 s (passive drift would have been upward) | `p_20261014-110744_Tset18.0_Kp1.csv` |

Loop gains: heating $L = 0.5 \times 0.485 = 0.24$; cooling $L = 0.5 \times 0.172 = 0.09$
and $1 \times 0.172 = 0.17$. All $\ll 1$.

Both directions have the correct sign: positive error sent HEAT and the block
warmed, negative error sent COOL and the block cooled below room temperature.
The heating run was stopped once the rise was clear, before steady state.

Discarded runs:

- `p_20261014-105149_Tset30.0_Kp0.5.csv`: started at 23.82 °C, about 1 °C above
  room temperature, so PWM 3 heating only roughly balanced the passive cooling
  (+0.07 °C in 200 s). Repeated from room temperature as `105821`.
- `p_20261014-105513_Tset30.0_Kp0.5.csv`: stopped after 6 s.
- `p_20261014-110056_Tset18.0_Kp0.5.csv`: started at 23.18 °C while the block was
  still relaxing toward room temperature after the heating run, so passive
  cooling and TEC cooling cannot be separated. Repeated from room temperature as `110522`.

Strip charts (`python python/module5_run_summary.py <runs> --part sign --t-amb 22.68`):

![Sign test, heating: Tset 30 C, Kp 0.5](../figures/module_05/p_20261014-105821_Tset30.0_Kp0.5.png)

![Sign test, cooling: Tset 18 C, Kp 0.5](../figures/module_05/p_20261014-110522_Tset18.0_Kp0.5.png)

![Sign test, cooling: Tset 18 C, Kp 1](../figures/module_05/p_20261014-110744_Tset18.0_Kp1.png)

Today's $T_{\mathrm{amb}}$ = 22.68 °C (stable baseline before the 11:05 cooling run, 14 Oct 2026).

## Part 3: Gain range and measured droop

**Gain range reasoning (recorded before running).**
Output of `python python/module5_gain_plan.py --t-set 30 --t-amb 23`:

- $P_{\mathrm{required}} = |e_0|/\chi_{T,h} = 7/0.485 = 14.4$ PWM counts.
- $P_0/P_{\mathrm{required}} = K_p\chi_T = L$. "$P_0$ well below $P_{\mathrm{required}}$"
  therefore means the same thing as small loop gain.
- The largest $K_p$ that keeps $P_0 \le 255$ is $255/7 = 36$ PWM/°C.

| Kp (PWM/°C) | L = Kp χ_h | Predicted P0 | P0 / P_required | Predicted droop (°C) | Predicted Tss (°C) | Predicted final PWM |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 0.24 | 3.5 | 0.24 | +5.63 | 24.37 | 2.8 |
| 1 | 0.49 | 7.0 | 0.49 | +4.71 | 25.29 | 4.7 |
| 2 | 0.97 | 14.0 | 0.97 | +3.55 | 26.45 | 7.1 |
| 4 | 1.94 | 28.0 | 1.94 | +2.38 | 27.62 | 9.5 |
| 8 | 3.88 | 56.0 | 3.88 | +1.43 | 28.57 | 11.5 |
| 16 | 7.76 | 112.0 | 7.76 | +0.80 | 29.20 | 12.8 |
| 32 | 15.52 | 224.0 | 15.52 | +0.42 | 29.58 | 13.6 |

The plan doubles $K_p$ from 0.5 to 32 PWM/°C. That moves $P_0$ from well below
$P_{\mathrm{required}}$ ($L = 0.24$) to well above it ($L \approx 16$) without
starting outside 0–255. Rerun the script with today's $T_{\mathrm{amb}}$ before class.

**Procedure for each gain:** start from PWM 0 at room temperature, press
*Start P control*, wait until the temperature settles or clearly fails to settle,
then press *Stop P control (PWM 0)*. Let the block return to room temperature
before the next gain. Then summarize the runs:

```bash
python python/module5_run_summary.py data/module_05/p_<run>.csv --part droop --t-amb <today's Tamb>
```

Runs of 14 Oct 2026; $K_p$ = 0.5 and 1 rerun on 17 Oct 2026. $T_{\mathrm{set}} = 30.0$ °C,
analysed with `python python/module5_run_summary.py <runs> --part droop`
($T_{\mathrm{amb}}$ = each run's baseline mean, column in the Part 4 table).

| $K_p$ (PWM/°C) | Predicted $P_0$ | Setpoint (°C) | Final Temperature (°C) | Droop (°C) | Final PWM | Steady (Module 4 rule)? | Notes (run file) |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 0.5 | 4.0 | 30.0 | 23.47 | +6.53 | 3.0 | flat within ±0.1 °C for the last 9 min at constant PWM 3; misses the strict rule (drift 0.17 °C in the last 60 s) because of room-temperature wander | 17 Oct, 12.7 min. `p_20261017-003102_Tset30.0_Kp0.5.csv` |
| 1 | 8.2 | 30.0 | 24.51 | +5.49 | 5.2 | yes | 17 Oct, 7.0 min. `p_20261017-005209_Tset30.0_Kp1.csv` |
| 2 | 14.1 | 30.0 | 26.24 | +3.76 | 7.4 | yes | `p_20261014-113219_Tset30.0_Kp2.csv` |
| 4 | 27.9 | 30.0 | 27.33 | +2.67 | 11.0 | marginal (drift 0.08 °C vs 0.03 °C) | `p_20261014-114135_Tset30.0_Kp4.csv` |
| 8 | 57.0 | 30.0 | 28.31 | +1.69 | 13.7 | yes | `p_20261014-114820_Tset30.0_Kp8.csv` |
| 16 | 123.8 | 30.0 | 28.99 | +1.01 | 16.1 | marginal (drift 0.022 °C vs 0.020 °C) | `p_20261014-115552_Tset30.0_Kp16.csv` |
| 32 | 255 (clamped from 255.1) | 30.0 | 29.46 | +0.54 | 17.5 | yes | overshoot, see Part 5. `p_20261014-120316_Tset30.0_Kp32.csv` |

Final temperature and final PWM are averages over the last 120 s of each run
(`--settle-seconds`). Steady means the Module 4 rule: over the last 60 s the net
drift is at most 2 × the noise.

Not used: `p_20261014-120709_Tset30.0_Kp32.csv` (5 lines, started by mistake while
the block was still at 29 °C).

Superseded: `p_20261014-111555_Tset30.0_Kp0.5.csv` and
`p_20261014-112316_Tset30.0_Kp1.csv` were stopped after 158 s and 183 s while
still rising (0.25 and 0.18 °C/min). They were rerun on 17 Oct from a block at room
temperature (22.00 °C, flat baseline) and run until flat. Lesson for the procedure:
"steady" before a run means back at the day's room temperature, not just a flat
trace. After a heating run the block dips below room temperature and is
momentarily flat at the bottom of the dip (Part 6).

Baseline caution: before the $K_p$ = 8, 16, and 32 runs the baseline was still
falling by 0.4–0.5 °C/min, and the starting temperatures dropped from 23.0 °C
(11:41) to 22.0 °C (12:03). The waits between these runs were only about 3 min.
The block was most likely in the post-heating dip below room temperature, not
following a 1 °C drop in the room (Part 6). For those runs the baseline mean is
not the room temperature.

![Droop vs Kp, measured and predicted](../figures/module_05/droop_vs_kp.png)

*Measured droop (filled; circles 14 Oct, diamonds 17 Oct) and the Module 4
prediction $e_0/(1+\chi_{T,h}K_p)$ (open squares, each run's own $T_{\mathrm{amb}}$;
shaded band, the model for the range of $T_{\mathrm{amb}}$ covered by the runs).
Made by `python python/module5_droop_plot.py`; compared in Part 4.*

## Part 4: Predicted droop from Module 4

**Model.** All Part 3 runs used a heating setpoint ($T_{\mathrm{set}}$ = 30 °C above
room temperature), so the heating susceptibility from Module 4 applies:
$\chi_{T,h}$ = +0.485 °C/count (`data/module_04/part4_steady_state.csv`). Two
relations hold at steady state:

$$
T = T_{\mathrm{amb}} + \chi_{T,h}P \quad\text{(open-loop response, Module 4)},
\qquad
P = K_p(T_{\mathrm{set}} - T) \quad\text{(P-only controller, heating, no clamp)}.
$$

**Derivation.** Substituting the controller into the open-loop response gives
$T = T_{\mathrm{amb}} + \chi_{T,h}K_p(T_{\mathrm{set}} - T)$. Subtracting both sides
from $T_{\mathrm{set}}$:

$$
T_{\mathrm{set}} - T = (T_{\mathrm{set}} - T_{\mathrm{amb}}) - \chi_{T,h}K_p(T_{\mathrm{set}} - T)
\;\Rightarrow\;
(T_{\mathrm{set}} - T)(1 + \chi_{T,h}K_p) = T_{\mathrm{set}} - T_{\mathrm{amb}},
$$

$$
\boxed{T_{\mathrm{set}} - T_{\mathrm{ss}} = \frac{T_{\mathrm{set}} - T_{\mathrm{amb}}}{1 + \chi_{T,h}K_p}},
\qquad
\frac{T_{\mathrm{set}} - T_{\mathrm{ss}}}{T_{\mathrm{set}} - T_{\mathrm{amb}}} = \frac{1}{1+L},
\quad L = \chi_{T,h}K_p .
$$

**Units.** $[\chi_{T,h}K_p] = \dfrac{^\circ\mathrm{C}}{\text{PWM count}}\cdot\dfrac{\text{PWM count}}{^\circ\mathrm{C}} = 1$,
so $L$ is dimensionless and the droop has the units of $e_0$ (°C).

**Conditions used.** The steady-state PWM must stay inside 0–255 and in the HEAT
direction, so that $P = K_p(T_{\mathrm{set}} - T)$ holds without clamping. All runs
ended in HEAT at $P$ = 3–18 counts, far from 255. $K_p$ = 32 saturated only during
the first 2 s of its transient. A cooling setpoint would use
$|\chi_{T,c}|$ = 0.172 °C/count and $|e_0|$ instead; no cooling droop runs were made.

**Predicted vs measured droop for every tested gain.** $T_{\mathrm{amb}}$ = each run's
baseline mean.

| $K_p$ (PWM/°C) | Date | $T_{\mathrm{amb}}$ (°C) | $e_0$ (°C) | $L$ | Measured droop (°C) | Predicted droop (°C) | Measured fraction | $1/(1+L)$ |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 17 Oct | 22.00 | 8.00 | 0.24 | +6.53 | +6.44 | 0.816 | 0.805 |
| 1 | 17 Oct | 21.82 | 8.18 | 0.49 | +5.49 | +5.51 | 0.671 | 0.673 |
| 2 | 14 Oct | 22.94 | 7.06 | 0.97 | +3.76 | +3.58 | 0.533 | 0.508 |
| 4 | 14 Oct | 23.01 | 6.99 | 1.94 | +2.67 | +2.38 | 0.382 | 0.340 |
| 8 | 14 Oct | 22.87 | 7.13 | 3.88 | +1.69 | +1.46 | 0.237 | 0.205 |
| 16 | 14 Oct | 22.26 | 7.74 | 7.76 | +1.01 | +0.88 | 0.131 | 0.114 |
| 32 | 14 Oct | 22.03 | 7.97 | 15.52 | +0.54 | +0.48 | 0.068 | 0.061 |

![Droop vs Kp, measured and predicted](../figures/module_05/droop_vs_kp.png)

*Measured droop (filled; circles 14 Oct, diamonds 17 Oct) with the Module 4
prediction for each run (open squares). The shaded band is the model
$(T_{\mathrm{set}} - T_{\mathrm{amb}})/(1 + \chi_{T,h}K_p)$ for $T_{\mathrm{amb}}$ between
the lowest and highest baseline (21.82–23.01 °C).*

![Fractional droop vs loop gain](../figures/module_05/fractional_droop_vs_L.png)

*The same data as a fractional droop against $L$, with $1/(1+L)$. Removing
$T_{\mathrm{amb}}$ by normalizing with $e_0$ puts both days on one curve.*

**The three limits, seen in the data.**

- $L \ll 1$ — almost all of the initial error remains: $K_p$ = 0.5 ($L$ = 0.24)
  predicts 80 % and measures 82 %. The block rose only 1.5 °C of the 8 °C needed.
- $L = 1$ — half remains: $K_p$ = 2 ($L$ = 0.97) predicts 0.51 and measures 0.53.
- $L \gg 1$ — the fraction is about $1/L$: $K_p$ = 32 ($L$ = 15.5) gives
  $1/L$ = 0.064 and $1/(1+L)$ = 0.061, and measures 0.068.

**How well the model does.** It explains the main trend, as the handout asks: as
$K_p$ grows 64-fold the droop falls from 6.5 °C to 0.54 °C, and every point lies on
or just above $1/(1+L)$. Quantitatively:

- The two small-gain reruns, started from a block at room temperature, agree to
  within 1.4 % and 0.3 %.
- The 14 Oct runs at $K_p$ = 2–32 lie 5–16 % above the prediction (0.06–0.29 °C in
  droop). Part 6 Q3 traces this to the starting state rather than to $\chi_{T,h}$.
  These runs started only about 3 min after the previous heating run, before the
  block and heat sink had returned to room temperature. The PWM actually applied
  implies an ambient 0.3–1.2 °C below the baseline used here.

## Part 5: Low- and high-gain transients

Definitions used here (handout Part 5):

- **Low gain:** $K_p$ for which $T$ approaches its eventual steady temperature
  $T_{\mathrm{ss}}$ without overshoot.
- **High gain:** $K_p$ for which $T$ overshoots $T_{\mathrm{ss}}$.
- **Overshoot:** after the step begins, $T$ crosses the value it finally settles
  to and then comes back. One overshoot is evidence of **underdamped** behaviour.
  Repeated crossings with shrinking deviations are **ringing**.

The software temperature limit stays active for every run. Each run is recorded
from rest. The run file holds the 30 s baseline before *Start* plus the complete
response, and the run continues until the Module 4 steady-state rule is met.

```bash
python python/module5_run_summary.py data/module_05/p_<low>.csv data/module_05/p_<high>.csv --part highgain --t-amb <Tamb>
```

How the script measures each quantity ($t = 0$ when P control starts):

| Quantity | Definition |
| --- | --- |
| Starting temperature $T_0$ | mean of the baseline before $t = 0$ |
| $T_{\mathrm{ss}}$ | mean of the last 120 s (`--settle-seconds`); the run must also pass the Module 4 steady-state rule (last 60 s, drift ≤ 2 × noise) |
| First peak, time to first peak | raw reading at the extreme of the first excursion past $T_{\mathrm{ss}}$ that leaves the band $\max(5\,\%$ of the step, 3 × noise sd$)$ (excursions found on a 5-point smoothed trace) |
| Overshoot | first peak − $T_{\mathrm{ss}}$ (°C), also as % of the step and whether it went past $T_{\mathrm{set}}$ |
| Later crossings | after an overshoot, each later half-cycle about $T_{\mathrm{ss}}$ whose deviation exceeds 3 × noise sd and keeps alternating in sign: none, one dip back, or ringing (two or more) |
| Saturation | time intervals in which $\lvert u\rvert > 255$ and the PWM was clamped |

| Response | $K_p$ (PWM/°C) | $T_{\mathrm{ss}}$ (°C) | First peak (°C) | Overshoot (°C) | Time to first peak (s) | Later crossings or ringing? | Saturation? |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Low gain: no overshoot | 2 | 26.24 | — (monotonic rise; highest reading 26.28 °C at 131 s, +0.04 °C, within noise) | 0 | — | none | no |
| High gain: overshoot | 32 | 29.46 | 32.16 | +2.70 (36 % of the step; 2.16 °C past $T_{\mathrm{set}}$) | 12.9 | ringing, decaying: −0.52 °C at 27 s, +0.20 °C at 37 s, −0.14 °C at 48 s, +0.05 °C at 57 s | yes, $\lvert u\rvert > 255$ (PWM 255) for 0–2 s; then COOL for 9.7–19.4 s, up to 69 counts |

Strip charts (both kept for Module 6, with their run CSVs). Each chart marks:

- the starting temperature $T(0)$ and $T_{\mathrm{set}}$;
- $T_{\mathrm{ss}}$ with its band;
- the first peak, with its temperature and time, and the overshoot;
- the later peaks and dips, labelled in a zoom inset;
- the signed PWM, with saturation intervals shaded;
- $K_p$ in PWM/°C, in the title. Each chart also
draws the one-lump exponential fit $T_{\mathrm{ss}} + (T_0 - T_{\mathrm{ss}})e^{-t/\tau}$
(the Module 4 fit), so the overshoot can be compared with the monotonic model directly.

Low gain, $K_p$ = 2 PWM/°C ($L$ = 0.97, `p_20261014-113219_Tset30.0_Kp2.csv`).
The trace starts at $T(0)$ = 22.88 °C (baseline mean 22.94 °C), with
$T_{\mathrm{set}}$ = 30 °C. The PWM starts at 14 counts and steps down to 7–8 as the
error shrinks; it never saturates. The temperature rises monotonically to
$T_{\mathrm{ss}}$ = 26.24 °C. The highest reading (26.28 °C at 131 s) is only
+0.04 °C above $T_{\mathrm{ss}}$, within noise, so there is no overshoot and no later
crossing. The trace follows the one-lump exponential with $\tau$ = 38 s closely,
except that the rise starts a few seconds late. The two small-gain reruns
($K_p$ = 0.5 and 1, 17 Oct) are also monotonic.

![Low gain Kp = 2: no overshoot](../figures/module_05/p_20261014-113219_Tset30.0_Kp2.png)

High gain, $K_p$ = 32 PWM/°C ($L$ = 15.5, `p_20261014-120316_Tset30.0_Kp32.csv`).
The trace starts at $T(0)$ = 21.95 °C (baseline mean 22.03 °C).

1. $u$ = 258 exceeds 255, so the PWM is clamped at 255 HEAT for the first 2 s.
2. The temperature passes $T_{\mathrm{set}}$ at about 9 s. The controller switches
   to COOL at 9.7 s, reaching up to 69 counts.
3. The temperature keeps rising for another 3 s and peaks at 32.16 °C at 12.9 s:
   2.70 °C above $T_{\mathrm{ss}}$ = 29.46 °C (36 % of the step) and 2.16 °C above
   $T_{\mathrm{set}}$.
4. It then rings with decaying amplitude: 28.94 °C at 27 s (−0.52 °C),
   29.66 °C at 37 s (+0.20), 29.32 °C at 48 s (−0.14), and 29.51 °C at 57 s (+0.05).
5. It is inside the ±0.37 °C settling band from 30 s on.

![High gain Kp = 32: overshoot](../figures/module_05/p_20261014-120316_Tset30.0_Kp32.png)

![Kp = 2 and 32 overlaid, raw and normalised](../figures/module_05/transient_overlay_highgain.png)

**How the shape changes with $K_p$.** The rise gets faster as $K_p$ increases:
the 10–90 % rise time is 147, 101, 72, 41, 24, 10, and 5 s for $K_p$ = 0.5, 1, 2,
4, 8, 16, and 32.

- Up to $K_p$ = 8 the highest reading is at most 0.05 °C above $T_{\mathrm{ss}}$, and
  it comes late (71–131 s), so it is noise or drift, not an overshoot.
- $K_p$ = 16 ($L$ = 7.8) is the first gain with a genuine early overshoot:
  29.16 °C at 18 s, +0.17 °C, about 8 × the noise. That is only 2.5 % of the step,
  inside the 5 % band used for the classification above. Its strip chart labels it
  "small overshoot".

The PWM panel of each strip chart shows the PWM the Arduino reports it actually
applied (solid, red heat / blue cool) and the PWM Python sent (dashed). The gap
between the two is the command delay discussed in Part 6.
- At $K_p$ = 32 ($L$ = 15.5) the overshoot is 36 % and the trace rings.

The transition from monotonic to underdamped therefore lies between $L \approx 4$
and $L \approx 8$. All seven runs are overlaid, raw and normalised, in
`docs/figures/module_05/transient_overlay_droop.png`.

**A delay at the start of every run.** In every run the first three readings after
*Start* (about 3 s) show no temperature change, for example
22.88, 22.90, 22.89, then 22.95 °C at $K_p$ = 2, and 21.95, 21.93, 21.92, then
22.46 °C at $K_p$ = 32 with PWM 255. Part of this is the loop itself: the Arduino
applies a command 0–3 s after the reading it was computed from (serial timing, see
Part 6), and each reading is a 1 s average. Counting from the moment the Arduino
reports the new PWM, there are still about 1–2 s in which the TEC is on but the
thermistor does not respond. At $K_p$ = 32 the same lag shows in reverse: the
temperature keeps rising for about 1 s after the COOL command was actually applied.
A one-lump model has no such delay. Part 6 shows that this total delay of about 3 s
is what produces the overshoot.

The script also prints rise time, undershoot, a damping estimate $\zeta$, and the
settling time. These are not required in Module 5 but are kept for Module 6.

## Part 6: Interpretation (for A3)

### One-lump model

The TEC, block, and thermistor are treated as one object at one uniform
temperature $T$, with thermal capacity

$$
C = \frac{dU}{dT} \approx mc_p ,
$$

where $U$ is the stored thermal energy (J), $m$ the mass (kg), and $c_p$ the
specific heat capacity (J/(kg K)). $C$ (J/°C = J/K) is the energy needed to raise
the lump's temperature by one degree. Under P-only control the energy balance is

$$
\frac{dU}{dt} = C\frac{dT}{dt} = P_uK_p(T_{\mathrm{set}} - T) - H(T - T_{\mathrm{amb}}).
$$

Units: $C$ [J/K], $P_u$ [W/PWM count], $K_p$ [PWM count/K], $H$ [W/K]. Every
term is in watts: the left side is the rate of change of stored energy.

- $P_u$ is the change in TEC heat flow into the lump per *signed* PWM count. It is
  not itself a power; $P_uK_p(T_{\mathrm{set}} - T)$ is the signed TEC heat flow in
  watts, adding heat when $e > 0$ and removing it when $e < 0$. A constant $P_u$
  is an approximation, best over a limited PWM and temperature range.
- $H$ is the total passive conductance to the room (W/K), combining every path by
  which the lump exchanges heat with its surroundings. $H(T - T_{\mathrm{amb}})$ is
  the heat lost to the room when the lump is warmer than the room; when it is
  colder the term is negative and the room heats the lump. Its reciprocal $1/H$
  (K/W) is the thermal resistance to the room.
- The model assumes one uniform temperature, linear heat loss, instantaneous
  measurement and actuation, and no saturation.

### 1. Why the setpoint cannot be held, and the steady-state droop

Suppose the lump is exactly at a setpoint above room temperature. Then
$e = 0$, so $u = 0$ and the TEC heat flow is zero. The room still removes
$H(T_{\mathrm{set}} - T_{\mathrm{amb}}) > 0$, so $dT/dt < 0$ and the lump cools
below the setpoint. That makes $e > 0$, which turns the heating back on. The
temperature settles where the commanded TEC heat flow exactly balances the
passive loss. For a setpoint below ambient the signs reverse: the room heats the
lump, it warms above the setpoint, $e < 0$, and the TEC cools just enough to
balance the heat leaking in.

Set $dT/dt = 0$:

$$
P_uK_p(T_{\mathrm{set}} - T_{\mathrm{ss}}) = H(T_{\mathrm{ss}} - T_{\mathrm{amb}}).
$$

Write $T_{\mathrm{ss}} - T_{\mathrm{amb}} = (T_{\mathrm{set}} - T_{\mathrm{amb}}) - (T_{\mathrm{set}} - T_{\mathrm{ss}})$
and collect the droop terms:

$$
(T_{\mathrm{set}} - T_{\mathrm{ss}})\left(P_uK_p + H\right) = H(T_{\mathrm{set}} - T_{\mathrm{amb}})
\quad\Rightarrow\quad
T_{\mathrm{set}} - T_{\mathrm{ss}} = \frac{T_{\mathrm{set}} - T_{\mathrm{amb}}}{1 + K_pP_u/H}.
$$

This is the Part 4 result with $\chi_{T,h} = P_u/H$, so $L = K_pP_u/H$.

Assumptions needed for agreement:

- one uniform temperature
- linear heat loss with constant $H$
- constant $P_u$ over the PWM and temperature range used, which also means the
  same $P_u$ that produced the Module 4 open-loop slope
- no PWM saturation
- the same $T_{\mathrm{amb}}$ as when $\chi_T$ was measured
- the run is truly at steady state
- no other heat source or control bias
- (for the time dependence only) instantaneous measurement and actuation

**In the measured runs.** Holding exactly 30 °C would need
$P_{\mathrm{required}} = e_0/\chi_{T,h} \approx 8/0.485 \approx 16$ counts, but at
$e = 0$ the controller commands 0. Each run therefore settles where
$K_p \times \text{droop}$ supplies the needed PWM. For example, $K_p$ = 2 settles at
$P_{\mathrm{ss}}$ = 7.4 counts with a droop of 3.76 °C, and $K_p$ = 32 at 17.5 counts
with 0.54 °C. Which assumptions held:

| Assumption | Held? |
| --- | --- |
| No PWM saturation at steady state | yes: $P_{\mathrm{ss}}$ = 3–18 counts |
| Constant $P_u$ (linear $T$ vs PWM) | approximately: the Module 4 slope is 0.452 °C/count over 0–12 counts vs 0.485 over 0–47 |
| Same $T_{\mathrm{amb}}$ as in Module 4 / a known $T_{\mathrm{amb}}$ | the main problem: yes for the 17 Oct reruns (22.00 °C at equilibrium); no for the 14 Oct high-gain runs, which started before the block and heat sink had recovered (Q3) |
| Truly at steady state | yes, except the superseded 14 Oct $K_p$ = 0.5 and 1 runs |
| One uniform temperature | no for transients (start delay, overshoot; see below), but it does not affect the steady state |
| Instantaneous measurement and actuation | no: 1 s averaged readings, a 0–3 s command delay (serial, since fixed), and a 1–2 s thermal lag. This does not affect the steady state, but it causes the high-gain overshoot (below) |

### 2. Susceptibility from the model

With the loop open ($u$ an independent input), the steady state gives
$0 = P_uu - H(T - T_{\mathrm{amb}})$, so

$$
\chi_{T,u} = \frac{dT}{du} = \frac{P_u}{H},
\qquad
\left[\frac{P_u}{H}\right] = \frac{\mathrm{W}/\text{PWM count}}{\mathrm{W}/\mathrm{K}} = \frac{\mathrm{K}}{\text{PWM count}} = \frac{^\circ\mathrm{C}}{\text{PWM count}}.
$$

Hence $\boxed{P_u = H\,\chi_{T,u}}$: the actuator strength is the susceptibility times
the conductance.

For heating, $u = P$, so $\chi_{T,h} = dT/dP = P_u/H$. For cooling, the Arduino
still receives the positive magnitude $P = -u$, so $dT/dP = -P_u/H$ and
$|\chi_{T,c}| = P_u/H$. The signed derivative with respect to $u$ is $P_u/H$ in both
directions. The measured values differ ($\chi_{T,h}$ = 0.485,
$|\chi_{T,c}|$ = 0.172 °C/count) because the real TEC is not symmetric: Joule
heating adds to Peltier heating and opposes Peltier cooling. A single $P_u$ is
therefore only valid within one direction.

**Physical interpretation.** $P_u/H$ compares TEC power per PWM count with passive
heat transfer per degree. It is not a ratio of the actual heat flows, which are
equal and opposite at steady state. A stronger actuator raises the susceptibility;
stronger coupling to the room lowers it. Thus $L = K_pP_u/H$ compares the
controller's thermal response per degree of error ($K_pP_u$, W/K) with the
environmental conductance ($H$, W/K).

- **$P_u$ doubles:** $\chi_T$ doubles. A stronger actuator moves the temperature
  further per count.
- **$H$ doubles:** $\chi_T$ halves. Stronger coupling to the room pulls the lump
  back toward ambient.
- **$C$ alone doubles:** $\chi_T$ is unchanged, so the steady-state droop is unchanged.

$C$ multiplies only $dT/dt$, and that term vanishes at steady state, so $C$ cannot
appear in the droop. It does set how fast the lump gets there:
$\tau_{\mathrm{cl}} = C/(H + P_uK_p) = \tau_{\mathrm{open}}/(1 + L)$ with
$\tau_{\mathrm{open}} = C/H$, so doubling $C$ doubles the settling time.

**Checked against the runs.** The droop in Part 4 was predicted without knowing $C$
at all, and it matched. The time constants fitted to the rises scale with $1/(1+L)$
at fixed $C/H$:

| $K_p$ | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $L$ | 0.24 | 0.49 | 0.97 | 1.94 | 3.88 | 7.76 | 15.5 |
| fitted $\tau_{\mathrm{cl}}$ (s) | 48 | 50 | 38 | 23 | 15 | 9 | 5 |
| $\tau_{\mathrm{cl}}(1+L) = C/H$ (s) | 60 | 74 | 74 | 69 | 74 | 77 | 83 |
| $75\,\mathrm{s}/(1+L)$ (s) | 60 | 51 | 38 | 26 | 15 | 9 | 5 |

$\tau_{\mathrm{open}} = C/H \approx 75$ s for $K_p$ = 1–16. ($K_p$ = 0.5 is distorted
by the PWM step from 4 to 3 counts; $K_p$ = 32 overshoots.) Feedback shortens the
response time by $1 + L$ but cannot change $C/H$. A lump with twice the heat
capacity would show every $\tau_{\mathrm{cl}}$ doubled and every droop unchanged.

### 3. Loop gain for the measured runs

**Directional selection of susceptibility.** All Part 3 runs used a heating
setpoint ($T_{\mathrm{set}} = 30$ °C, above room temperature), so the TEC was
heating and the correct susceptibility is $\chi_{T,h} = 0.485$ °C/count. This
yields $L = 0.485\,K_p$:

| $K_p$ (PWM/°C) | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $L$ | 0.24 | 0.49 | 0.97 | 1.94 | 3.88 | 7.76 | 15.5 |
| Measured fraction | 0.82 | 0.67 | 0.53 | 0.38 | 0.24 | 0.13 | 0.068 |
| $1/(1+L)$ | 0.80 | 0.67 | 0.51 | 0.34 | 0.20 | 0.11 | 0.061 |
| Fraction with the wrong slope, $1/(1+0.172\,K_p)$ | 0.92 | 0.85 | 0.74 | 0.59 | 0.42 | 0.27 | 0.15 |

Using the cooling magnitude $|\chi_{T,c}| = 0.172$ by mistake would predict about
twice the measured droop at high gain (0.15 instead of 0.068 at $K_p$ = 32). The
heating slope is clearly the correct choice. The direction matters because Joule
heating adds to Peltier heating but opposes Peltier cooling, resulting in
$\chi_{T,h} \approx 2.8\,|\chi_{T,c}|$.

**Defining the small-gain regime.** Only $K_p$ = 0.5 ($L$ = 0.24) qualifies as
genuinely small ($L \ll 1$), where roughly 80% of the initial error is predicted
to remain. $K_p$ = 1 ($L$ = 0.49) is not much smaller than 1. $K_p$ = 2 has
$L \approx 1$, so half the error remains. $K_p \ge 4$ represents strong feedback
($L \gg 1$, fraction $\approx 1/L$). Notably, a gain of $K_p$ = 1 applied in the
cooling direction would yield $L$ = 0.17, which is a small gain (as seen in the
Part 2 sign test). A numerical value of $K_p$ alone does not determine whether the
gain is small.

**Small-gain runs (17 Oct).** Both small-gain reruns started from a block at room
temperature. The $K_p$ = 0.5 run started after a flat 49 s baseline at 22.00 °C.
The $K_p$ = 1 run started at 21.82 °C, still slightly below the 22.00 °C room
temperature after the dip following the previous run. The measured fractions are
0.816 and 0.671, against $1/(1+L)$ = 0.805 and 0.673, yielding deviations of +1.4%
and −0.3%.

A more rigorous verification uses the integer PWM that was actually applied. The
steady state must satisfy the open-loop relation
$T_{\mathrm{ss}} = T_{\mathrm{amb}} + \chi_{T,h}P_{\mathrm{applied}}$:

| $K_p$ | $u$ at steady state | $P_{\mathrm{applied}}$ (mean, last 120 s) | $22.00 + 0.485\,P_{\mathrm{applied}}$ (°C) | Measured $T_{\mathrm{ss}}$ (°C) | Implied $T_{\mathrm{amb}} = T_{\mathrm{ss}} - \chi_{T,h}P_{\mathrm{applied}}$ (°C) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 3.27 | 3.00 | 23.46 | 23.47 | 22.01 |
| 1 | 5.49 | 5.21 (toggles 5/6) | 24.53 | 24.51 | 21.98 |

The implied ambient matches the measured room temperature (22.00 °C) to within
0.02 °C in both runs. In the small-gain regime, the Module 4 slope
$\chi_{T,h} = 0.485$ °C/count is therefore correct to about 1%, provided
$T_{\mathrm{amb}}$ is measured with the block at equilibrium and the integer PWM
is accounted for.

Applying the same check to the 14 Oct runs reveals an implied ambient that falls
through the session: 22.65, 22.00, 21.67, 21.18, and 20.97 °C for $K_p$ = 2, 4, 8,
16, and 32. This is 0.3–1.2 °C below each run's starting temperature, with the gap
largest after runs featuring large initial PWM bursts. Therefore, the
discrepancies observed on 14 Oct are a property of the starting state, not an
error in $\chi_{T,h}$.

**Accounting for the falling baselines.** Before the $K_p$ = 2, 8, 16, and 32
runs, the block had not finished relaxing: its baseline was still falling by
0.2–0.5 °C/min. The temperature the block was relaxing toward was therefore below
the baseline mean. This target can be estimated from the open-loop time constant.
(The section "Temperature dips below room temperature" argues that this target was
set by a heat sink still cold from the previous heating run.)

**Open-loop time constant from the runs themselves.** The one-lump model gives
$\tau_{\mathrm{cl}} = C/(H + P_uK_p) = \tau_{\mathrm{open}}/(1+L)$. The fitted
closed-loop time constants give an almost constant $\tau_{\mathrm{cl}}(1+L)$: 74,
69, 74, 77, and 83 s for $K_p$ = 2, 4, 8, 16, and 32 respectively. Thus,
$\tau_{\mathrm{open}} \approx 75$ s, consistent with the Module 4 bound of
$\tau \lesssim 100$ s.

**Relaxing baseline.** A block relaxing toward $T_{\mathrm{amb}}$ with time
constant $\tau_{\mathrm{open}}$ satisfies
$dT/dt = -(T - T_{\mathrm{amb}})/\tau_{\mathrm{open}}$, so
$T_{\mathrm{amb}} \approx T_{\mathrm{end}} + \tau_{\mathrm{open}}\,(dT/dt)_{\mathrm{baseline}}$.

| $K_p$ | Baseline slope (°C/min) | Baseline mean (°C) | Extrapolated $T_{\mathrm{amb}}$ (°C) | $P_{\mathrm{ss}}$ (counts) | $\chi_{\mathrm{eff}}$ with baseline mean (°C/count) | Fraction (baseline mean) | Fraction (extrapolated) | $1/(1+L)$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | −0.21 | 22.94 | 22.63 | 7.4 | 0.44 | 0.533 | 0.510 | 0.508 |
| 4 | −0.02 | 23.01 | 22.99 | 11.0 | 0.39 | 0.382 | 0.381 | 0.340 |
| 8 | −0.53 | 22.87 | 22.07 | 13.7 | 0.40 | 0.237 | 0.213 | 0.205 |
| 16 | −0.49 | 22.26 | 21.53 | 16.1 | 0.42 | 0.131 | 0.119 | 0.114 |
| 32 | −0.38 | 22.03 | 21.45 | 17.5 | 0.42 | 0.068 | 0.063 | 0.061 |

Here $\chi_{\mathrm{eff}} = (T_{\mathrm{ss}} - T_{\mathrm{amb}})/P_{\mathrm{ss}}$ is the
susceptibility the apparatus appears to have when the baseline mean is used as
$T_{\mathrm{amb}}$ and $P_{\mathrm{ss}}$ is the mean applied PWM over the last 120 s.

Using the extrapolated ambient, the $K_p$ = 2, 8, 16, and 32 runs agree with the
theoretical $1/(1+L)$ to within 0.4–4%, using the unmodified Module 4
$\chi_{T,h} = 0.485$. Only the $K_p$ = 4 run, whose baseline was already flat,
remains 12% above the prediction. Thus, most of the apparent ~14% deficit in $\chi$
(with the baseline mean as $T_{\mathrm{amb}}$, $\chi_{\mathrm{eff}}$ = 0.39–0.44
°C/count, about 0.415 on average, instead of 0.485) came from using an
overestimated $T_{\mathrm{amb}}$, not from a failure of the
model. (Because the extrapolation relies on the one-lump relaxation, this serves
as a consistency check rather than an independent proof.)

**Remaining discrepancies.** In order of importance:

1. **$T_{\mathrm{amb}}$ uncertainty:** The extrapolation assumes a single
   exponential relaxation toward a fixed temperature. In reality, the block was
   most likely relaxing toward a heat sink still cooled by the previous run, which
   warms back to room temperature on a slower time scale. The extrapolated value is
   therefore an effective ambient for the duration of the run, not the true room
   temperature. An error of 0.3 °C in $T_{\mathrm{amb}}$ shifts the high-gain
   fractions by about 4%.
2. **Non-linearity in $T$ vs. PWM:** The Module 4 slope between PWM 0 and 12 is
   0.452 °C/count, below the global 0.485 fit. This 7% smaller $L$ at low PWM could
   account for about half of the leftover 12% at $K_p$ = 4.
3. **Not at steady state:** The $K_p$ = 4 and 16 runs only just miss the Module 4
   steady-state rule; the remaining drift is a few hundredths of a degree. Room
   temperature also wanders by about ±0.1 °C over a few minutes, setting a
   measurement floor of ±1–2%.
4. **Integer PWM:** Because $P = \mathrm{round}(|u|)$, a rounding error shifts the
   droop by at most ~3% of the initial error. At low gain, the error locks in (e.g.,
   at $K_p$ = 0.5, $u \approx 3.27$ is always sent as 3, a systematic 1.6% larger
   droop). This matches the +1.4% seen in the $K_p$ = 0.5 rerun.
5. **Things that do not explain it:** Saturation lasted only the first 2 s of the
   $K_p$ = 32 run, and the overshoot decayed within 30 s. Neither affects the
   steady state measured over the final 120 s. Thermistor offset cancels in
   $T_{\mathrm{ss}} - T_{\mathrm{amb}}$ if it is the same at both temperatures.

**Conclusion.** With the directional heating susceptibility, the one-lump
steady-state model predicts the fractional droop to within 1.4% for the small-gain
runs (which started from equilibrium), and to within a few percent for four of the
five 14 Oct runs, once $T_{\mathrm{amb}}$ is replaced by the effective ambient the
block was actually relaxing toward. The same model successfully predicts the
measured $\tau_{\mathrm{cl}}(1+L) \approx$ constant.

### First-order expectation and overshoot

Subtracting the steady-state balance from the full one-lump equation, the
deviation $\theta = T - T_{\mathrm{ss}}$ obeys
$C\,d\theta/dt = -(H + P_uK_p)\,\theta$, i.e.

$$
\frac{d\theta}{dt} = -\frac{\theta}{\tau_{\mathrm{cl}}},
\qquad \tau_{\mathrm{cl}} = \frac{C}{H + P_uK_p},
\qquad \theta(t) = \theta(0)e^{-t/\tau_{\mathrm{cl}}}.
$$

Here the exponential base $e$ is Euler's number, not the temperature error. This approaches $T_{\mathrm{ss}}$ monotonically: it
cannot cross $T_{\mathrm{ss}}$, overshoot, ring, or oscillate. The low-gain trace
should look like this exponential. A clear overshoot in the high-gain trace
therefore shows that the one-lump model is missing physics. Possible causes:

- thermal delay between the TEC face and the thermistor (a second thermal mass)
- the about 1 s measurement and averaging delay
- discrete sampling and actuation once per second
- sensor noise amplified by large $K_p$
- PWM saturation at the start of a high-gain step

This mismatch motivates the two-lump model in Module 6.

Observed: the high-gain run ($K_p$ = 32 PWM/°C) **did** overshoot $T_{\mathrm{ss}}$
by 2.70 °C, even 2.16 °C past $T_{\mathrm{set}}$. It then rang with decaying
amplitude (−0.52, +0.20, −0.14 °C), and it kept rising for about 3 s after the
controller had switched to COOL. The low-gain run ($K_p$ = 2 PWM/°C) followed the
exponential fit with $\tau$ = 38 s, apart from a delay of about 3 readings at the
start. Every run shows that delay. The one-lump model can produce neither the
delay nor the overshoot.

#### The Physical Origin of the High-Gain Overshoot

**The overshoot requires a delay in the loop.** The `python/module5_delay_sim.py`
script simulates the one-lump model with realistic loop timing: 1.07 s averaged
readings, integer PWM clamped to 255, $\chi_{T,h}$ = 0.485 °C/count, and
$\tau_{\mathrm{open}}$ = 75 s. A command delay $d$ is added between a reading and
the resulting PWM.

| $K_p$ = 32 | First peak | First dip | Second peak | First four readings (°C) |
| --- | --- | --- | --- | --- |
| Measured | +2.70 °C at 12.9 s | −0.52 °C at 27 s | +0.20 °C at 37 s | 21.95, 21.93, 21.92, 22.46 |
| One-lump, $d$ = 0 | no overshoot (0 %) | — | — | 21.95, 22.84, 24.50, 25.85 |
| One-lump, $d$ = 1.3 s | +0.30 °C (4 %) | — | — | 21.95, 21.95, 22.51, 24.22 |
| One-lump, $d$ = 3.0 s | +2.46 °C at 11.8 s | −0.79 °C at 22.5 s | +0.26 °C at 33 s | 21.95, 21.95, 21.95, 21.99 |

With a delay of $d$ = 3 s, the simulation also reproduces the onset of overshoot
between $K_p$ = 8 and 16, yielding a 1% overshoot at $K_p$ = 16 (measured 3%).
Without a delay, the one-lump model cannot overshoot at any gain. A total loop
delay of about 3 s—comparable to the closed-loop time constant at $K_p$ = 32—
explains the overshoot, its magnitude, its timing, and the gain at which it
appears.

![Kp = 32 measured vs one-lump model with loop delay](../figures/module_05/delay_sim_p_20261014-120316_Tset30.0_Kp32.png)

**Where the ~3 s delay comes from.** The total delay has two components, which the
run files allow us to separate:

1. **Software/serial delay (≈1.5 s on average):** The `pwm_arduino` column shows
   when the Arduino actually applied each command. In the $K_p$ = 32 run, a command
   took effect within 1 reading in 33% of changes, after 2 readings in 46%, and
   after 3 readings in 21% (i.e., 0–3 s). This was caused by the `SerialLink`
   thread holding the port lock while waiting for the next line. This is not
   physics and was fixed on 17 Oct 2026. The link now locks only writes, reducing
   the reply delay from a median of 504 ms to 2 ms on a simulated Arduino. All
   Module 5 run files were recorded with the old, slower timing.
2. **Thermal lag (≈1–2 s):** Even counting from the moment the Arduino reports the
   new PWM, the thermistor responds late. For example, at $K_p$ = 2, the PWM was
   applied before the first reading, yet the next two 1 s averages showed no rise.
   Heat must conduct through the TEC ceramic, paste, and block before reaching the
   thermistor. This represents a second thermal state.

**Ruling out other causes.** Sensor noise (~0.02 °C) is negligible. Saturation
lasted only 2 s and reduced the drive, so it cannot cause the overshoot. The 1 s
averaging and sampling are included in the simulation but produce no overshoot
without the extra delay.

**A hint of thermal lag.** The measured ringing has a slightly longer period
(about 24 s) and a shallower first dip (−0.52 °C) compared to the pure-delay
simulation (about 21 s, −0.79 °C). A lag arising from heat capacity smooths and
slows the response more than a pure time shift does.

**Conclusion.** The high-gain overshoot is caused by a total feedback loop delay
of about 3 s, which the one-lump model omits. Roughly half of this delay was our
own serial timing, which has now been fixed. The remainder is a genuine thermal lag
between the TEC and the thermistor (a second thermal mass). Together with the
post-heating dip below room temperature, this strongly motivates the two-lump
model in Module 6. A repeat of the $K_p$ = 32 test with the serial fix should show
less overshoot if this explanation is correct.

### Temperature dips below room temperature after P control stops

**Observation (17 Oct).** Room temperature before the session: 22.00 °C (flat
49 s baseline). Preceding run: the $K_p$ = 0.5 rerun, 12.7 min of heating at PWM
4 → 3 (`p_20261017-003102_Tset30.0_Kp0.5.csv`), stopped at Arduino time 813 s.
With PWM 0 from then on, the terminal log shows:

| Arduino time (s) | $T$ (°C) | |
| ---: | ---: | --- |
| 813 | 23.36 | P control stopped |
| ≈ 995 | 22.00 | back at the pre-run room temperature, still falling |
| ≈ 1080 | 21.77 | minimum, 0.23 °C below room temperature |
| ≈ 1220 | 21.98 | recovered almost to room temperature |
| ≈ 1300 | 21.80 | **a second dip**, PWM still 0 |
| 1316 | 21.83 | $K_p$ = 1 rerun started |

![Block temperature after P control was switched off](../figures/module_05/post_stop_undershoot_screenshot.png)

*GUI screenshot covering 930–1233 s, PWM 0 throughout. The GUI writes run files
only while P control is on (plus a 30 s baseline), so this relaxation is recorded
only in the screenshot and the terminal log.*

**What this does and does not show.** A passive two-lump relaxation (below) can
produce one dip below room temperature, but not a second one: a sum of two decaying
exponentials has at most one extremum. The second dip of 0.18 °C at PWM 0 therefore
means the surroundings themselves (room air, bench) wander by about 0.2 °C over a
few minutes. The same wander is visible during the $K_p$ = 0.5 plateau, which ranged
over 23.33–23.52 °C at a constant PWM 3. The 0.23 °C dip after this *low*-PWM run
is about the same size as that wander, and PWM 3 pumps little heat out of the heat
sink. So this dip alone does not prove the heat-sink mechanism. The much larger
deficits after the *high*-gain runs on 14 Oct (0.7–1.5 °C, table below) remain the
stronger evidence for it.

**Why the one-lump model cannot do this.** With PWM 0 the one-lump model gives
$C\,dT/dt = -H(T - T_{\mathrm{amb}})$, so $T - T_{\mathrm{amb}} = (T_0 - T_{\mathrm{amb}})e^{-t/\tau_{\mathrm{open}}}$.
The block can only approach room temperature from one side. It cannot cross
$T_{\mathrm{amb}}$, and it cannot reverse direction. A dip below room temperature
followed by a recovery requires either a second thermal reservoir that is colder
than the room when the TEC is switched off, or a change of the room temperature
itself.

**Explanation: the heat sink is cooled while the TEC heats the block.** A TEC
heats the block by pumping heat *out of* its other face, i.e. out of the heat sink
or mounting plate on the far side. During a heating run the heat sink therefore
cools below room temperature. When P control stops:

1. **Fast step:** the warm block loses heat both to the room and, through the
   TEC's own thermal conductance, to the cold heat sink. It falls on the fast time
   scale ($\tau \approx$ 75 s) toward a temperature between the heat-sink and room
   temperatures, i.e. below room temperature.
2. **Slow step:** the heat sink, with its larger heat capacity, warms back to room
   temperature slowly. The block, now coupled to it, rises with it.

In a two-lump model (block $C_1$, heat sink $C_2$) this is
$T_{\mathrm{block}} - T_{\mathrm{amb}} = a\,e^{-t/\tau_{\mathrm{fast}}} + b\,e^{-t/\tau_{\mathrm{slow}}}$
with $a > 0$ and $b < 0$: the sum crosses zero, reaches a minimum, and recovers.
This is the same missing second thermal state as the start-up delay and the
$K_p$ = 32 overshoot in Part 5. It is further evidence for the two-lump model in
Module 6.

**The same effect in the 14 Oct data.** The baseline before each Part 3 run can be
compared with the one-lump relaxation from the end of the previous run, using
$T_{\mathrm{room}}$ = 23.0 °C (the flat baselines at 11:23 and 11:41) and
$\tau_{\mathrm{open}}$ = 75 s:

| Previous run → next run | Previous run ended at (°C) | Initial PWM of previous run | Wait (min) | One-lump expectation (°C) | Measured at start (°C) | Difference (°C) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| $K_p$ 1 → 2 | 25.11 | 7 | 5.5 | 23.03 | 22.89 | −0.14 |
| $K_p$ 2 → 4 | 26.27 | 14 | 5.1 | 23.06 | 23.00 | −0.06 |
| $K_p$ 4 → 8 | 27.30 | 28 | 3.0 | 23.39 | 22.71 | −0.68 |
| $K_p$ 8 → 16 | 28.32 | 58 | 2.7 | 23.61 | 22.13 | −1.48 |
| $K_p$ 16 → 32 | 29.00 | 126 | 3.3 | 23.43 | 21.94 | −1.49 |

(Wait = time from the end of one run to the start of the next run's baseline,
from the file time stamps.)

After the low-gain runs with long waits, the block was back near room temperature.
After the high-gain runs, which started with a large PWM burst (58 and 126 counts)
and were followed by only about 3 min of waiting, the block was 0.7–1.5 °C *below*
the one-lump expectation and still falling. That fits a heat sink cooled more by
the bigger bursts. A drop of the room itself by more than 1 °C within about 15 min
is less likely, though it cannot be excluded without a separate room thermometer.

**Consequences.**

- The "room cooled during the session" reading of the falling baselines (Part 3,
  Q3) is replaced by this heat-sink explanation. The $T_{\mathrm{amb}}$ extrapolated
  in Q3 is the effective ambient the block saw during a few-minute run, which is
  partly set by the still-cold heat sink.
- A flat trace is not enough to start a run: the trace is also flat at the bottom
  of the dip. Before each run, wait until the block is back at the day's room
  temperature (measured before the first run), or about 15 min after a heating run.
- A prediction to test: after a *cooling* run the heat sink is warmed, so after
  stopping the block should rise *above* room temperature and then fall back.
  (Weak support from 14 Oct: at 11:22, after the cooling sign tests, the block
  was at 22.88 °C, above the 22.68 °C measured at 11:05. A small heating run was
  done in between.)
- To separate the two causes, record the relaxation after a high-gain run
  (large heat-sink cooling) and after a low-gain run (little), together with a
  separate room thermometer. Log with the Module 4 GUI
  (`python/module4_control_gui.py`), which writes every reading, or save the
  Module 5 terminal output.

## Oral review questions: P control

1. *Setpoint above room temperature, why can't P control hold it?* At the setpoint
   $u = 0$, but the room still removes heat, so $T$ falls until the error
   commands enough heating to balance the loss. Below ambient, the room heats
   the lump and $T$ rises above the setpoint until the cooling balances the heat leak.
2. *Same TEC, different insulation.* The better-insulated apparatus has smaller
   $H$, so it has larger $\chi_T = P_u/H$, larger $L$ at the same $K_p$, and less
   droop. The actuator $P_u$ and the gain $K_p$ are held fixed.
3. *Is $K_p = 1$ small?* Not by itself, because $K_p$ has units (PWM/°C). You need
   the susceptibility $\chi_T$ for the direction being driven. Here
   $L = 1 \times 0.485 = 0.49$ for heating and $L = 1 \times 0.172 = 0.17$ for
   cooling, so it is small for cooling but not much smaller than 1 for heating.
   The data agree: $K_p$ = 1 left 67 % of the heating error (Part 4).
4. *Double $C$ only.* Susceptibility is unchanged and steady-state droop is
   unchanged. The settling time $\tau_{\mathrm{cl}} = C/(H + P_uK_p)$ doubles.
   Measured here: $C/H = \tau_{\mathrm{cl}}(1+L) \approx 75$ s at every gain, so
   doubling $C$ would make it 150 s.

## Evidence checklist (S10–S11)

| Evidence | Where | Done? |
| --- | --- | --- |
| Low-gain sign test (heat and cool) | Part 2 table + run files + strip charts | ☑ |
| Chosen gain range and calculation | Part 3 gain plan | ☑ |
| Droop table and low-/high-gain transient table | Parts 3 and 5 | ☑ |
| Measured and predicted droop on one graph | `docs/figures/module_05/droop_vs_kp.png` | ☑ |
| Derivation linking Part 4 and the one-lump model | Part 6 | ☑ |
| Low-gain strip chart and annotated high-gain strip chart with the first overshoot | `docs/figures/module_05/` + Part 5 table | ☑ |
| Exact controller, sketch, raw-data filenames | Files table + run tables | ☑ |
| Explanation of droop and of why overshoot is inconsistent with the one-lump exponential | Part 6 | ☑ |

## AI use note

- the P-control mode of the GUI, which imports the Module 4 GUI's serial,
  parsing
- the gain-plan, run-summary, and droop-plot scripts (the run summary reuses the
  Module 4 steady-state rule and exponential fit from `steady_state_analysis.py`)
- the derivation text in Part 6

The control law was checked against the handout's restrictions: one fixed $K_p$,
only $u = K_p(T_{\mathrm{set}} - T)$, with the clamp and the safety stop as
constraints..
