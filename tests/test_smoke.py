"""Fast end-to-end check: imports, a few environment steps on the 2x2 grid, and actions from trained models."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "gui"))

from common import apply_max_green, make_env  # noqa: E402  (also sets SUMO_HOME)
from evaluate import load_controller  # noqa: E402


@pytest.mark.parametrize("kind", ["sdqnmix", "cdqnmix", "ppomix"])
def test_trained_model_controls_grid(kind):
    policy = load_controller(2, kind, 0)
    env = make_env("normal", 0, 0, num_seconds=100, comm=bool(getattr(policy, "comm", False)))
    try:
        obs = env.reset()
        policy.reset(env)
        assert len(obs) == 4
        for _ in range(5):
            actions = apply_max_green(env, policy.act(obs))
            assert set(actions) == set(obs)
            assert all(a in (0, 1) for a in actions.values())
            obs, _, _, _ = env.step(actions)
    finally:
        env.close()


def test_dashboard_config_lists_models():
    import server

    grids = server.config()["grids"]
    assert "sdqnmix" in [c["id"] for c in grids[2]]
    assert "sdqnmix" in [c["id"] for c in grids[3]]
