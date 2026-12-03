"""Run and render one deterministic diagnostic drive per upstream scenario."""
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("OFFSCREEN_RENDERING", "1")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gym
import numpy as np
from PIL import Image
import highway_env  # registers the author's scenarios


def check(scenario, preview=False):
    random.seed(2)
    np.random.seed(2)
    env = gym.make(scenario).unwrapped
    env.seed(2)
    env.configure({"screen_width": 1000, "screen_height": 280, "scaling": 6})
    try:
        obs = env.reset()
        assert obs.shape == (11, 5)
        frames = []
        for step in range(1, 101):
            # A scripted merge request exercises MPC and the released training shield.
            action = 0 if env.vehicle.lane_index == ("b", "c", 1) else 1
            obs, reward, done, info = env.step(env.check_action(action, "simple"))
            assert np.isfinite(obs).all() and np.isfinite([reward, info["cost"]]).all()
            if preview:
                frame = env.render(mode="rgb_array")
                assert frame.max() > frame.min(), "Renderer produced a blank image"
                frames.append(Image.fromarray(frame))
            if done:
                break
        assert done, "Diagnostic drive exceeded its step budget"
        if frames:
            path = Path(__file__).with_name("simulator_preview.gif")
            frames[0].save(path, save_all=True, append_images=frames[1:], duration=240, loop=0)
        print(scenario, step, "decisions", "success", info["success"], "crash", info["crashed"])
    finally:
        env.close()


if __name__ == "__main__":
    check("merge_game_env-v0", preview=True)
    check("merge_eval_low_density-v0")
    check("merge_eval_high_density-v0")
