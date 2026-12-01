# Phys 39 Module 5 - Part 6: can loop delay alone explain the high-gain overshoot?
#
# Simulates the one-lump P-controlled block with the real loop timing and
# compares it with a measured run:
#   C dT/dt = P_u u - H (T - Tamb)   written as   dT/dt = (chi*u - (T - Tamb)) / tau_open
#   readings: 1.07 s averages (as the Arduino prints them)
#   command:  u = Kp (Tset - T_reading), P = round(|u|) clamped to 255, sign = direction
#   delay:    the command takes effect `delay` seconds after the reading it was computed from
#
# chi = 0.485 C/count (Module 4 heating slope) and tau_open = 75 s (from tau_cl (1+L) of the
# Part 3 runs). With delay = 0 the one-lump model cannot overshoot; the question is how much
# delay is needed to reproduce the measured overshoot.
#
# The measured command lag comes from the run file: pwm_arduino is the PWM the Arduino
# reports applying, so the number of readings between pwm_cmd and the matching pwm_arduino
# brackets the serial/command delay.
#
# Usage (from the repository root):
#   python python/module5_delay_sim.py data/module_05/p_20261014-120316_Tset30.0_Kp32.csv
# Figure: docs/figures/module_05/delay_sim_<run>.png

import argparse
from collections import Counter
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from module5_common import MODULE5_FIG_DIR, module4_susceptibility, read_run

READ_PERIOD = 1.07     # s between Arduino readings (1000 x 1 ms plus overhead)
TAU_OPEN = 75.0        # s, from tau_cl (1 + L) in Part 6 Q3
PWM_MAX = 255
DT = 0.01              # s, integration step


def simulate(kp, t_set, t_start, t_amb, chi, delay, t_end, tau_open=TAU_OPEN):
    """One-lump P control with averaged readings and a command delay.

    Returns (reading times, reading temperatures, applied signed PWM at each reading)."""
    T = t_start
    acc, n_acc = 0.0, 0
    next_read = READ_PERIOD
    applied = 0.0
    queue = []                                    # (time it takes effect, signed PWM)

    def command(T_read, t_read):
        u = kp * (t_set - T_read)
        p = min(PWM_MAX, int(abs(u) + 0.5))
        queue.append((t_read + delay, p if u >= 0 else -p))

    command(T, 0.0)                               # first command from the reading at t = 0
    ts, Ts, Ps = [0.0], [T], [0.0]
    for i in range(int(t_end / DT)):
        t = i * DT
        while queue and queue[0][0] <= t:
            applied = queue.pop(0)[1]
        T += DT * (chi * applied - (T - t_amb)) / tau_open
        acc += T
        n_acc += 1
        if t >= next_read:
            T_read = acc / n_acc
            acc, n_acc = 0.0, 0
            ts.append(t)
            Ts.append(T_read)
            Ps.append(applied)
            command(T_read, t)
            next_read += READ_PERIOD
    return np.array(ts), np.array(Ts), np.array(Ps)


def command_lag(run, on):
    """How many readings after pwm_cmd the Arduino reports it as applied (changes only)."""
    cmd = list(zip(run["pwm_cmd"].astype(int), run["dir_cmd"]))
    ard = list(zip(run["pwm_arduino"].astype(int),
                   np.where(run["heat_cool"] == 1, "HEAT", "COOL")))
    lags = Counter()
    for i in range(3, len(cmd)):
        if not on[i]:
            continue
        for k in (1, 2, 3):
            j = i - k
            if on[j] and ard[i] == cmd[j] and cmd[j] != cmd[j - 1]:
                lags[k] += 1
                break
    return lags


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run", type=Path, help="measured run CSV")
    ap.add_argument("--delays", type=float, nargs="+", default=[0.0, 1.3, 3.0],
                    help="command delays to simulate (s)")
    ap.add_argument("--t-amb", type=float, default=None,
                    help="ambient for the model (C); default: start temperature")
    args = ap.parse_args()

    run = read_run(args.run)
    on = run["control_on"].astype(bool)
    t = run["time_s"] - run["time_s"][on][0]
    T = run["temperature_C"]
    kp = float(run["Kp"][on][0])
    t_set = float(run["setpoint_C"][on][0])
    T_start = float(T[on][0])
    t_amb = args.t_amb if args.t_amb is not None else T_start
    chi, _ = module4_susceptibility()
    t_end = float(t[on][-1])

    lags = command_lag(run, on)
    total = sum(lags.values())
    print(f"{args.run.name}: Kp {kp:g}, Tset {t_set:g} C, start {T_start:.2f} C, "
          f"model Tamb {t_amb:.2f} C, chi {chi:.3f} C/count, tau_open {TAU_OPEN:g} s")
    print("Command applied k readings after it was computed (from pwm_arduino): "
          + ", ".join(f"k={k}: {n} ({100 * n / total:.0f} %)" for k, n in sorted(lags.items())))
    print("  k = 1 means within 0-1.07 s, k = 2 within 1.07-2.14 s, k = 3 within 2.14-3.2 s")

    win = (t >= -5) & (t <= min(t_end, 80))
    fig, (ax, axp) = plt.subplots(2, 1, figsize=(9, 7), sharex=True,
                                  gridspec_kw={"height_ratios": [2, 1]})
    ax.plot(t[win], T[win], "k.-", lw=1.2, ms=4, label="measured")
    signed = np.where(run["heat_cool"] == 1, run["pwm_arduino"], -run["pwm_arduino"])
    axp.step(t[win], signed[win], "k", where="post", lw=1.2, label="measured (Arduino-applied)")

    T_ss_meas = float(np.mean(T[on][t[on] >= t_end - 120]))
    for d, c in zip(args.delays, ["tab:gray", "tab:orange", "tab:red", "tab:purple", "tab:green"]):
        ts, Ts, Ps = simulate(kp, t_set, T_start, t_amb, chi, d, min(t_end, 200))
        ss = float(np.mean(Ts[ts >= ts[-1] - 60]))
        k = int(np.argmax(Ts))
        print(f"  delay {d:.1f} s: peak {Ts[k]:.2f} C at {ts[k]:.1f} s, "
              f"overshoot {Ts[k] - ss:+.2f} C ({100 * (Ts[k] - ss) / (ss - T_start):.0f} % of step); "
              f"first readings {np.round(Ts[:4], 2)}")
        sel = ts <= 80
        ax.plot(ts[sel], Ts[sel], "-", color=c, lw=1.5,
                label=f"one-lump + {d:.1f} s command delay")
        axp.step(ts[sel], Ps[sel], color=c, where="post", lw=1)
    k = int(np.argmax(T[on]))
    print(f"  measured: peak {T[on][k]:.2f} C at {t[on][k]:.1f} s, overshoot "
          f"{T[on][k] - T_ss_meas:+.2f} C ({100 * (T[on][k] - T_ss_meas) / (T_ss_meas - T_start):.0f} %); "
          f"first readings {np.round(T[on][:4], 2)}")

    ax.axhline(t_set, color="green", ls="--", lw=1, label=f"Tset = {t_set:g} °C")
    ax.set_ylabel("Temperature (°C)")
    ax.set_title(f"Kp = {kp:g} PWM/°C: measured vs one-lump model with loop delay\n{args.run.name}",
                 fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    axp.axhline(0, color="black", lw=0.6)
    axp.set_ylabel("Applied signed PWM")
    axp.set_xlabel("Time since P control started (s)")
    axp.grid(alpha=0.3)
    axp.legend(fontsize=8)
    fig.tight_layout()
    MODULE5_FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = MODULE5_FIG_DIR / f"delay_sim_{args.run.stem}.png"
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
