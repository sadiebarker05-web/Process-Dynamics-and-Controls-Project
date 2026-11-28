"""Basic validation tests for the two-tank cascade model."""

import numpy as np
from two_tanks_cascade import independent_validation_step, compare_cascade_vs_single


def test_independent_step_response():
    ok, err = independent_validation_step()
    assert ok, f"Step response mismatch too large: {err}"


def test_cascade_improves_disturbance_rejection():
    """Cascade should show smaller peak deviation after the disturbance."""
    res = compare_cascade_vs_single(disturbance_time=30.0, disturbance_mag=1.0)
    t = res["t"]
    # Look at the window after the disturbance
    mask = t > 30.0
    peak_single = np.max(np.abs(res["y_d_single"][mask]))
    peak_cascade = np.max(np.abs(res["y_d_cascade"][mask]))
    assert peak_cascade < peak_single, (
        f"Cascade did not improve rejection: single={peak_single:.3f}, cascade={peak_cascade:.3f}"
    )


if __name__ == "__main__":
    test_independent_step_response()
    test_cascade_improves_disturbance_rejection()
    print("All tests passed.")
