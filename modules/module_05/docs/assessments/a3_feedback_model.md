# A3: Feedback Data and Lumped-Model Memo

Team: TEC_10: Tianren · Phys 39, Fall 2026 · Due Wednesday 21 October, 6:00 PM
(Moodle PDF `A3_Yin.pdf`).

> **Status (17 Oct).** Question 1 and the P-control part of Question 2 are drafted
> from the Module 5 data (runs of 14 and 17 Oct 2026). Still needed:
>
> - Question 2: the three PI runs and a downward step for the largest P and PI gains.
> - Questions 3 and 5: the two-lump simulations (Module 6, Part II).
> - Question 4: PI steady state and windup.
>
> Material already collected for Questions 3 and 5 is listed under those headings.
> All numbers come from the run files in `data/module_05/` and
> `data/module_05/p_runs_summary.csv`.

## 1. One-lump model and P-control predictions

**Model.** Treat the TEC, block, and thermistor as one lump at temperature $T$ with
heat capacity $C$ (J/K), coupled to the room by a conductance $H$ (W/K). The TEC
delivers $P_u$ watts per signed PWM count $u$:

$$
C\frac{dT}{dt} = P_u\,u - H\,(T - T_{\mathrm{amb}}).
$$

With a constant open-loop input $u$, the steady state is
$T_{\mathrm{ss}} - T_{\mathrm{amb}} = (P_u/H)\,u$, so the susceptibility is
$\chi = P_u/H$ (°C/count). Dividing the balance by $H$ gives

$$
\tau\frac{dT}{dt} = \chi\,u - (T - T_{\mathrm{amb}}), \qquad \tau = \frac{C}{H},
$$

so the open-loop response relaxes exponentially with time constant $\tau$.

**Measured parameters.**

- $\chi_h$ = 0.485 °C/count when heating and $|\chi_c|$ = 0.172 °C/count when
  cooling (Module 4 steady-state fits, `data/module_04/part4_steady_state.csv`).
  Joule heating adds to Peltier heating and opposes Peltier cooling, so
  $\chi_h \approx 2.8\,|\chi_c|$.
- $\tau \approx 75$ s, from the P runs ($\tau_{\mathrm{cl}}(1+L)$, see below),
  consistent with the Module 4 bound $\tau \lesssim 100$ s.

For heating the model is therefore $(75\ \mathrm{s})\,dT/dt = 0.485\,u - (T - T_{\mathrm{amb}})$.

**P control.** With $u = K_p(T_{\mathrm{set}} - T)$,

$$
\tau\frac{dT}{dt} = \chi K_p (T_{\mathrm{set}} - T) - (T - T_{\mathrm{amb}}).
$$

Setting $dT/dt = 0$ gives the droop, and rewriting the equation in terms of
$T - T_{\mathrm{ss}}$ gives the closed-loop time constant:

$$
T_{\mathrm{set}} - T_{\mathrm{ss}} = \frac{T_{\mathrm{set}} - T_{\mathrm{amb}}}{1 + \chi K_p},
\qquad
\tau\frac{dT}{dt} = -(1 + \chi K_p)(T - T_{\mathrm{ss}})
\;\Rightarrow\;
\tau_{\mathrm{cl}} = \frac{\tau}{1 + \chi K_p}.
$$

The dimensionless loop gain is $L = \chi K_p$:
$[\chi K_p] = (^\circ\mathrm{C/count})(\mathrm{count}/^\circ\mathrm{C}) = 1$.

**Why a larger $K_p$ both reduces droop and speeds up the response.** $K_p$ sets
how much TEC power is commanded per degree of error. At steady state the TEC must
supply the heat the room removes. With more power per degree, a smaller error is
enough, so the remaining fraction of the initial error is $1/(1+L)$. Away from
steady state, the same extra power per degree pushes the temperature back faster,
at the rate $(1+L)/\tau$.

Because $K_p$ has units, only $L$ says whether a gain is small. The same
$K_p$ = 1 PWM/°C gives $L$ = 0.49 for heating but 0.17 for cooling. The heating
slope must be used for the 30 °C setpoint: with $|\chi_c|$ instead, the predicted
fraction at $K_p$ = 32 would be 0.15 instead of the measured 0.068.

**Comparison with measurement.** All runs used $T_{\mathrm{set}}$ = 30 °C (heating).

*A representative prediction.* $K_p$ = 0.5 ($L$ = 0.24) was started from a block at
equilibrium at $T_{\mathrm{amb}}$ = 22.00 °C. The model predicts
$T_{\mathrm{ss}}$ = 23.56 °C. With the integer PWM actually applied (3 counts,
since $u$ = 3.27 is rounded down), $T_{\mathrm{ss}} = T_{\mathrm{amb}} + \chi_h P$
= 23.46 °C. We measured **23.47 °C**. For $K_p$ = 1 the corresponding numbers are
24.53 °C predicted (mean applied PWM 5.21) and **24.51 °C** measured.

*Droop over the whole gain range.*

| $K_p$ (PWM/°C) | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $L$ | 0.24 | 0.49 | 0.97 | 1.94 | 3.88 | 7.76 | 15.5 |
| Measured droop (°C) | 6.53 | 5.49 | 3.76 | 2.67 | 1.69 | 1.01 | 0.54 |
| Measured fraction | 0.816 | 0.671 | 0.533 | 0.382 | 0.237 | 0.131 | 0.068 |
| $1/(1+L)$ | 0.805 | 0.673 | 0.508 | 0.340 | 0.205 | 0.114 | 0.061 |
| fitted $\tau_{\mathrm{cl}}$ (s) | 48 | 50 | 38 | 23 | 15 | 9 | 5 |
| $\tau_{\mathrm{cl}}(1+L)$ (s) | 60 | 74 | 74 | 69 | 74 | 77 | 83 |

$K_p$ = 0.5 and 1: 17 Oct, started from equilibrium. $K_p$ = 2–32: 14 Oct.
Fractions use each run's baseline mean as $T_{\mathrm{amb}}$.

![Droop vs Kp](../figures/module_05/droop_vs_kp.png)

![Fractional droop vs L](../figures/module_05/fractional_droop_vs_L.png)

**What agrees.**

- The droop falls 12-fold over a 64-fold range of $K_p$ and follows $1/(1+L)$. The
  two runs started from equilibrium agree to within 1.4 % and 0.3 %.
- $\tau_{\mathrm{cl}}(1+L)$ stays at 69–77 s for $K_p$ = 1–16, as
  $\tau_{\mathrm{cl}} = \tau/(1+L)$ requires, so feedback shortens the response time
  by $1+L$ without changing $\tau = C/H$.

**What does not quite agree, and why.** The 14 Oct runs at $K_p$ = 2–32 lie 5–16 %
above $1/(1+L)$. These runs started only about 3 min after the previous heating run,
while the baseline was still falling by 0.2–0.5 °C/min. Using the PWM actually
applied, $T_{\mathrm{ss}} - \chi_h P$ implies an ambient 0.3–1.2 °C below the
baseline used. The excess is therefore a property of the starting state (block and
heat sink not yet back at room temperature), not of $\chi_h$. Extrapolating each
falling baseline with $\tau$ = 75 s brings $K_p$ = 2, 8, 16, and 32 within
0.4–4 % of $1/(1+L)$. That is a self-consistency check, since $\tau$ comes from the
same model. $K_p$ = 4 stays 12 % high. About half of that is explained by the
smaller Module 4 slope at low PWM (0.452 °C/count over 0–12 counts).

The one-lump model fails for the high-gain *transient*: $K_p$ = 32 overshoots by
36 %, which a first-order model cannot do (Question 2).

## 2. Experimental Goldilocks plots and step-response metrics

### Part 1: Experimental Goldilocks plots

> **Placeholder.** The Module 6 protocol requires six *new* matched runs: P low,
> intermediate, and high, then PI with one $K_p$ and low, intermediate, and high
> $K_i$. Each run must contain an upward and a downward step between the same two
> setpoints, and must show $u_P$, $u_I$, and the applied PWM. The Module 5 traces
> below (upward step only) show what the P runs should look like. They will be
> replaced by the S14 runs.

Each strip chart shows the measured temperature (output $y$) and the signed PWM
(input $u$). The PWM panel shows the PWM the Arduino reports it applied (solid; red
heat, blue cool) and the PWM Python sent (dashed). Upward step from room temperature
to $T_{\mathrm{set}}$ = 30 °C.

**P, low gain: $K_p$ = 2 PWM/°C ($L$ = 0.97).** The temperature rises slowly and
monotonically (10–90 % rise 72 s) and stops 3.76 °C short of the setpoint.

![P low gain Kp = 2](../figures/module_05/p_20261014-113219_Tset30.0_Kp2.png)

**P, medium gain: $K_p$ = 16 PWM/°C ($L$ = 7.8).** The rise is fast (10 s), the
droop is 1.01 °C, and there is only a small overshoot (+0.17 °C, 2.5 % of the
step).

![P medium gain Kp = 16](../figures/module_05/p_20261014-115552_Tset30.0_Kp16.png)

**P, high gain: $K_p$ = 32 PWM/°C ($L$ = 15.5).** The PWM saturates at 255 for 2 s.
The temperature overshoots by 2.70 °C, goes 2.16 °C past the setpoint, and rings
with decaying amplitude before settling with a 0.54 °C droop.

![P high gain Kp = 32](../figures/module_05/p_20261014-120316_Tset30.0_Kp32.png)

**PI, low / medium / high gain:** ____ (Module 6 runs).

### Part 2: Step-response metrics

Definitions (`python/module5_run_summary.py`; $t = 0$ when control starts):

- **Rise time:** time from 10 % to 90 % of the step $T_{\mathrm{ss}} - T_0$.
- **Percent overshoot:** (first peak − $T_{\mathrm{ss}}$) / step × 100, using the raw
  reading at the extreme.
- **Settling time:** last time outside $T_{\mathrm{ss}}$ ± max(5 % of the step,
  3 × noise sd).
- **Steady-state error:** $T_{\mathrm{set}} - T_{\mathrm{ss}}$, with
  $T_{\mathrm{ss}}$ the mean of the last 120 s.
- **Oscillation period:** twice the mean time between successive extrema.

| Largest gain | Step | Rise time 10–90 % | Overshoot | Settling time (band) | Steady-state error | Oscillation period |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P, $K_p$ = 32 | up, 22.0 → 30 °C | 5.4 s | 36 % (+2.70 °C at 12.9 s) | 30 s (±0.37 °C) | 0.54 °C | 22 s (peak to peak 24 s) |
| P, $K_p$ = 32 | down | ____ | ____ | ____ | ____ | ____ |
| PI, largest $K_i$ | up | ____ | ____ | ____ | ____ | ____ |
| PI, largest $K_i$ | down | ____ | ____ | ____ | ____ | ____ |

For comparison, the medium gain ($K_p$ = 16) rises in 9.7 s, overshoots 2.5 %,
settles within 14 s (±0.34 °C), and leaves 1.01 °C of droop.

**Note on the measured transients.** The overshoot comes from delay in the loop.
In the one-lump simulation with the real loop timing
(`python/module5_delay_sim.py`), no overshoot occurs without delay. With a total
command delay of about 3 s, the simulation gives +2.46 °C at 11.8 s for
$K_p$ = 32 (measured +2.70 °C at 12.9 s), about 1 % at $K_p$ = 16, and none at
$K_p \le 8$. About 1.5 s of that delay was a software artifact: the GUI's
`SerialLink` delayed commands by 0–3 s. It was fixed on 17 Oct, after these runs.
The rest is thermal lag between the TEC and the thermistor. Module 6 runs, made with
the fix, should therefore overshoot less at the same gain.

## 3. Simulation Goldilocks plots and experiment-theory comparison

*(Module 6, Part II.)* Material already in hand:

- The parameters to share across all six simulations: $\chi_h$ = 0.485 and
  $|\chi_c|$ = 0.172 °C/count, $\tau \approx 75$ s, PWM limit 255, setpoint 30 °C
  from about 22 °C.
- The one-lump-plus-delay comparison for $K_p$ = 32
  (`docs/figures/module_05/delay_sim_p_20261014-120316_Tset30.0_Kp32.png`). The
  measured ringing is slower (period about 24 s vs 21 s) and its first dip shallower
  (−0.52 °C vs −0.79 °C) than with a pure delay, as expected if part of the lag is a
  second heat capacity.

## 4. PI steady state, assumptions, and windup

*(Module 6.)*

## 5. Model limits and gain selection

*(Module 6, Part II.)* Observations to use:

- **Thermal lag.** Even after the Arduino reports the new PWM, the thermistor
  responds 1–2 s late. At $K_p$ = 2 the next two 1 s averages show no rise, where the
  one-lump model predicts +0.05 and +0.14 °C. At $K_p$ = 32 the temperature still
  rose for about 1 s after COOL was applied.
- **Heat-sink memory.** After the high-gain runs on 14 Oct (initial PWM bursts of 58
  and 126 counts, about 3 min wait), the next baseline was 0.7–1.5 °C below the
  one-lump relaxation from the end of the previous run. This is consistent with a
  heat sink cooled by the TEC while it heated the block. After a low-PWM run on
  17 Oct the block dipped 0.23 °C below room temperature after stopping, but a
  second 0.18 °C dip at PWM 0 shows that the room itself wanders by about 0.2 °C, so
  that dip alone is not conclusive.

## Data and code

| Item | File |
| --- | --- |
| P controller (GUI) | `python/module5_p_control_gui.py` (control law lines 94–95) |
| Arduino sketch | `arduino/module5_p_control/module5_p_control.ino` |
| Run files | `data/module_05/p_<date-time>_Tset<T>_Kp<Kp>.csv` (list in `docs/module_notes/module_05_p_control.md`, Parts 2–5) |
| Run summary, strip charts | `python/module5_run_summary.py`, `data/module_05/p_runs_summary.csv` |
| Droop plots | `python/module5_droop_plot.py` |
| Loop-delay simulation | `python/module5_delay_sim.py` |
| Full derivations and analysis | `docs/module_notes/module_05_p_control.md`, Part 6 |
