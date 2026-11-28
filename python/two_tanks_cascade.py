"""Linear transfer-function model of two tanks in series with cascade control.

Primary controlled variable: level of tank 2 (h2).
Secondary controlled variable: level of tank 1 (h1).
Disturbance: step change in inlet flow to tank 1 (d).

Transfer functions (deviation variables):
    Gp1(s) = K1 / (tau1*s + 1)     # h1 / u   (u = manipulated valve/flow)
    Gp2(s) = K2 / (tau2*s + 1)     # h2 / h1
    Gd(s)  = Kd / (tau1*s + 1)     # h1 / d   (disturbance path)

Controllers are PI (form Kc*(1 + 1/(tauI*s))).
Cascade can be toggled on/off.
"""

import numpy as np
from scipy import signal


def make_tf(num, den):
    """Create a scipy.signal.TransferFunction, ensuring proper form."""
    return signal.TransferFunction(num, den)


def pi_controller(Kc, tauI):
    """PI controller transfer function: Kc * (tauI*s + 1) / (tauI*s)."""
    if tauI <= 0:
        raise ValueError("tauI must be positive")
    return make_tf([Kc * tauI, Kc], [tauI, 0])


def tank_tf(K, tau):
    """First-order tank: K / (tau*s + 1)."""
    return make_tf([K], [tau, 1])


def closed_loop_single(Gp, Gc):
    """Simple feedback closed-loop: Y/SP = Gc*Gp / (1 + Gc*Gp)."""
    open_loop = signal.series(Gc, Gp)
    return signal.feedback(open_loop, 1)


def cascade_closed_loop(Gp1, Gp2, Gc1, Gc2, Gd):
    """Cascade closed-loop system.

    Secondary loop around Gp1 with Gc1.
    Primary loop around (secondary closed-loop * Gp2) with Gc2.
    Disturbance enters at the inlet of tank 1.
    Returns systems for h2/SP and h2/d.
    """
    # Secondary closed-loop (h1 / h1_sp)
    sec_cl = closed_loop_single(Gp1, Gc1)
    # Primary plant = sec_cl * Gp2
    primary_plant = signal.series(sec_cl, Gp2)
    # Primary closed-loop (h2 / h2_sp)
    prim_cl = closed_loop_single(primary_plant, Gc2)

    # Disturbance path: d -> h1 (through Gd) -> secondary loop effect -> h2
    # Approximate: disturbance rejection via secondary loop
    # h2/d = Gd * (1 / (1 + Gc1*Gp1)) * Gp2 * (primary feedback factor)
    # More accurately using the full structure:
    # For simplicity and teaching: compute responses via simulation of signals
    return prim_cl, sec_cl


def simulate_response(sys, t, U=None):
    """Step or forced response. If U is None, unit step."""
    if U is None:
        t, y = signal.step(sys, T=t)
    else:
        t, y, _ = signal.lsim(sys, U, t)
    return t, y


def compare_cascade_vs_single(
    K1=1.0, tau1=5.0,
    K2=1.0, tau2=10.0,
    Kd=1.0,
    Kc2=2.0, tauI2=8.0,   # primary
    Kc1=5.0, tauI1=2.0,   # secondary (faster)
    t_end=100.0, n_points=500,
    disturbance_time=20.0, disturbance_mag=0.5,
    setpoint=1.0,
):
    """Generate time responses with and without cascade for a setpoint change
    followed by a disturbance.

    Returns dict of time series for plotting.
    """
    t = np.linspace(0, t_end, n_points)

    Gp1 = tank_tf(K1, tau1)
    Gp2 = tank_tf(K2, tau2)
    Gd = tank_tf(Kd, tau1)          # disturbance affects h1 like the valve

    Gc2 = pi_controller(Kc2, tauI2)
    Gc1 = pi_controller(Kc1, tauI1)

    # --- Single-loop (primary only, no secondary) ---
    plant_single = signal.series(Gp1, Gp2)
    cl_single = closed_loop_single(plant_single, Gc2)

    # --- Cascade ---
    sec_cl = closed_loop_single(Gp1, Gc1)
    plant_cascade = signal.series(sec_cl, Gp2)
    cl_cascade = closed_loop_single(plant_cascade, Gc2)

    # Input signals: setpoint step at t=0, disturbance step at disturbance_time
    U_sp = np.ones_like(t) * setpoint
    U_d = np.zeros_like(t)
    U_d[t >= disturbance_time] = disturbance_mag

    # Responses (approximate by applying inputs to the closed-loop systems)
    # For teaching clarity we compute setpoint response and disturbance response separately
    _, y_sp_single = simulate_response(cl_single, t, U_sp)
    _, y_sp_cascade = simulate_response(cl_cascade, t, U_sp)

    # Disturbance response (open relative to primary for illustration;
    # secondary loop rejects before it reaches tank 2)
    # Path: d -> Gd -> (secondary sensitivity) -> Gp2
    sens_sec = signal.feedback(1, signal.series(Gc1, Gp1))  # 1/(1+Gc1*Gp1)
    dist_path_single = signal.series(Gd, Gp2)
    dist_path_cascade = signal.series(signal.series(Gd, sens_sec), Gp2)

    _, y_d_single = simulate_response(dist_path_single, t, U_d)
    _, y_d_cascade = simulate_response(dist_path_cascade, t, U_d)

    # Total response = setpoint + disturbance (linear system)
    y_single = y_sp_single + y_d_single
    y_cascade = y_sp_cascade + y_d_cascade

    return {
        "t": t,
        "y_single": y_single,
        "y_cascade": y_cascade,
        "y_sp_single": y_sp_single,
        "y_sp_cascade": y_sp_cascade,
        "y_d_single": y_d_single,
        "y_d_cascade": y_d_cascade,
        "params": {
            "K1": K1, "tau1": tau1, "K2": K2, "tau2": tau2,
            "Kc2": Kc2, "tauI2": tauI2, "Kc1": Kc1, "tauI1": tauI1,
            "disturbance_time": disturbance_time, "disturbance_mag": disturbance_mag,
        },
    }


def independent_validation_step():
    """Simple independent check: analytical first-order step response vs scipy."""
    K, tau = 2.0, 4.0
    sys = tank_tf(K, tau)
    t = np.linspace(0, 20, 200)
    _, y_num = signal.step(sys, T=t)
    y_ana = K * (1 - np.exp(-t / tau))
    max_err = np.max(np.abs(y_num - y_ana))
    return max_err < 1e-6, max_err


if __name__ == "__main__":
    ok, err = independent_validation_step()
    print(f"Independent validation passed: {ok} (max error = {err:.2e})")

    result = compare_cascade_vs_single()
    print("Simulation finished. Keys:", list(result.keys()))
    print("Final h2 single-loop:", result["y_single"][-1])
    print("Final h2 cascade:", result["y_cascade"][-1])
