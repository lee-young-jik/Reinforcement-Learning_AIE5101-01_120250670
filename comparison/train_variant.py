"""Register a reward-only variant, then execute the author's training program."""
import copy
import json
import math
import os
from pathlib import Path
import random
import runpy
import sys

import gym
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src/agent")]
from highway_env.envs.merge_game_env import Merge_game_env

from merge_reversal import ReversalMonitor

RAMP = ("b", "c", 1)


def neighbors(env):
    """Closest mainline cars in front and behind, excluding the ego car."""
    ego = env.vehicle
    cars = [v for v in env.road.vehicles if v is not ego and v.lane_index[0] in ("a", "b", "c") and v.lane_index[2] == 0]
    ahead = [v for v in cars if v.position[0] >= ego.position[0]]
    behind = [v for v in cars if v.position[0] < ego.position[0]]
    return (min(ahead, key=lambda v: v.position[0], default=None),
            max(behind, key=lambda v: v.position[0], default=None))


def acceleration_bonus(env):
    """Probe a copy for two seconds. Reject a crash or insufficient front clearance."""
    numpy_state, python_state = np.random.get_state(), random.getstate()
    try:
        probe = copy.deepcopy(env)
        initial_speed = probe.vehicle.speed
        for _ in range(2 * probe.config["policy_frequency"]):
            probe._simulate(3)  # upstream FASTER action
            front, _ = neighbors(probe)
            if any(v.crashed for v in probe.road.vehicles):
                return 0.
            if front is not None:
                clearance = front.position[0] - probe.vehicle.position[0] - (front.LENGTH + probe.vehicle.LENGTH)/2
                if clearance < max(5., probe.vehicle.speed):  # 1 s headway
                    return 0.
        return float(np.clip((probe.vehicle.speed - initial_speed) / 5., 0, 1))
    finally:
        np.random.set_state(numpy_state)
        random.setstate(python_state)


class RewardMerge(Merge_game_env):
    def __init__(self, variant, **kwargs):
        self.variant = variant
        self.e_steps = 0
        self.e_penalty_events = 0
        self.e_exempt_events = 0
        super().__init__(**kwargs)

    def _reset(self):
        self.wait_seconds = 0.
        self.started = False
        self.reversal_monitor = ReversalMonitor()
        super()._reset()

    def step(self, action):
        if self.variant == "E":
            self.reversal_monitor.update(self)
            previous_exempt = self.reversal_monitor.risk_exempt_reversals
        before = self.have_changed
        bonus = 0.
        if self.variant in ("B", "BC", "BD") and not self.started and self.vehicle.lane_index == RAMP:
            if self.check_action(0, "simple") == 0:
                if action == 0:
                    bonus = math.exp(-self.wait_seconds / 2.)
                    self.started = True
                else:
                    self.wait_seconds += 1 / self.config["policy_frequency"]
        obs, reward, done, info = super().step(action)
        if not before and self.have_changed and not self.vehicle.crashed:
            if self.variant in ("C", "BC"):
                speeds = [v.velocity[0] for v in neighbors(self) if v is not None]
                if speeds:
                    mismatch = np.mean(np.abs(np.array(speeds) - self.vehicle.velocity[0]))
                    bonus += math.exp(-mismatch / 5.)
            if self.variant in ("D", "BD"):
                bonus += acceleration_bonus(self)
        if self.variant == "E":
            bonus = -float(self.reversal_monitor.update(self))
            info.update(self.reversal_monitor.metrics())
        if any(v.crashed for v in self.road.vehicles):
            bonus = 0.
        if self.variant == "E":
            self.e_steps += 1
            self.e_penalty_events += int(bonus < 0)
            self.e_exempt_events += self.reversal_monitor.risk_exempt_reversals - previous_exempt
            if self.e_steps % 1000 == 0:
                print("E_REWARD_AUDIT " + json.dumps(dict(pid=os.getpid(), steps=self.e_steps,
                    penalty_events=self.e_penalty_events, risk_exempt_events=self.e_exempt_events)), flush=True)
        info["bonus"] = bonus
        return obs, reward + bonus, done, info


if __name__ == "__main__":
    variant = os.environ["MERGE_VARIANT"]
    assert variant in ("B", "C", "D", "E", "BC", "BD")
    name = f"merge_reward_{variant}-v0"
    gym.register(name, entry_point=RewardMerge, kwargs=dict(
        gym.spec("merge_game_env-v0")._kwargs, variant=variant))
    sys.argv.extend(["--env", name])
    runpy.run_path(str(ROOT / "src/agent/sac_discrete_nstep.py"), run_name="__main__")
