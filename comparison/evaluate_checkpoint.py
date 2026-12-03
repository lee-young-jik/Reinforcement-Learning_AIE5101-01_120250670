"""Evaluate with the training shield; write one complete row per scenario."""
import argparse
import csv
from functools import partial
from multiprocessing import Pool
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src/agent")]
import gym
import highway_env
import numpy as np
import torch
from train_variant import RAMP, neighbors, acceleration_bonus
from merge_reversal import ReversalMonitor


def setup(checkpoint):
    global actor
    torch.set_num_threads(1)
    actor = torch.load(checkpoint, map_location="cpu").eval()


@torch.no_grad()
def episode(case, shield, audit_probe=False):
    density, seed = case
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    env = gym.make(f"merge_eval_{density}_density-v0").unwrapped
    try:
        env.seed(seed)
        env.configure({"cooperative_prob": 0.8, "mpc_control": True})
        obs = env.reset()
        reversal_monitor = ReversalMonitor()
        reversal_monitor.update(env)
        cost = 0.
        merge_s = None
        wait_s = 0.
        started = False
        mismatch = None
        follower = None
        peak_brake = None
        merge_speed = None
        gain_2s = None
        entry_x = float(env.road.network.get_lane(RAMP).start[0])
        entry_s = merge_delay = merge_distance = None
        dt = 1 / env.config["policy_frequency"]
        trace = [float(env.vehicle.velocity[0])]
        probe_bonus = None
        merge_step = None
        front_gap = rear_gap = None
        for step in range(1, 1001):
            action = int(actor.step(torch.from_numpy(obs[1:].flatten()).float())[0])
            if shield:
                action = env.check_action(action, "simple")
            if not started and env.vehicle.lane_index == RAMP and env.check_action(0, "simple") == 0:
                if action == 0:
                    started = True
                else:
                    wait_s += dt
            previous_speed = follower.velocity[0] if follower is not None else None
            prev_x = float(env.vehicle.position[0])
            obs, _, done, info = env.step(action)
            reversal_monitor.update(env)
            x = float(env.vehicle.position[0])
            if entry_s is None and prev_x < entry_x <= x:
                entry_s = (step - 1 + (entry_x - prev_x) / (x - prev_x)) * dt
            trace.append(float(env.vehicle.velocity[0]))
            cost += info["cost"]
            seconds = step / env.config["policy_frequency"]
            if merge_s is None and env.have_changed:
                if audit_probe:
                    probe_bonus = acceleration_bonus(env)
                merge_s = seconds
                if entry_s is not None:
                    merge_delay = seconds - entry_s
                    merge_distance = x - entry_x
                merge_step = step
                merge_speed = env.vehicle.velocity[0]
                front, follower = neighbors(env)
                if front is not None:
                    front_gap = front.position[0] - env.vehicle.position[0] - (front.LENGTH + env.vehicle.LENGTH)/2
                if follower is not None:
                    rear_gap = env.vehicle.position[0] - follower.position[0] - (follower.LENGTH + env.vehicle.LENGTH)/2
                speeds = [v.velocity[0] for v in (front, follower) if v is not None]
                if speeds:
                    mismatch = np.mean(np.abs(np.array(speeds) - merge_speed))
            if merge_s is not None and 0 < seconds - merge_s <= 2:
                if previous_speed is not None:
                    brake = max(0., (previous_speed - follower.velocity[0]) / dt)
                    peak_brake = max(peak_brake or 0., brake)
                if seconds - merge_s == 2:
                    gain_2s = env.vehicle.velocity[0] - merge_speed
            if done:
                break
        offsets = range(-4, 5)
        window = {f"vx_{k:+d}": trace[merge_step+k] if merge_step is not None
                  and 0 <= merge_step+k < len(trace) else None for k in offsets}
        full = all(v is not None for v in window.values())
        acceleration = np.diff(list(window.values())) / dt if full else None
        jerk = np.diff(acceleration) / dt if full else None
        return dict(**reversal_monitor.metrics(), **({"probe_bonus": probe_bonus} if audit_probe else {}), entry_s=entry_s, merge_delay_s=merge_delay, merge_distance_m=merge_distance,
                    **window, front_gap_m=front_gap, rear_gap_m=rear_gap,
                    merge_vx=merge_speed, mean_accel_2s=None if gain_2s is None else gain_2s/2,
                    percent_gain_2s=100*gain_2s/merge_speed if gain_2s is not None and merge_speed > 1 else None,
                    ego_peak_brake=max(0., -min(acceleration)) if full else None,
                    rms_jerk=float(np.sqrt(np.mean(jerk**2))) if full else None,
                    density=density, seed=seed, done=int(done), crash=int(info["crashed"]),
                    goal=int(info["success"] and not info["crashed"]), cost=cost,
                    any_crash=int(any(v.crashed for v in env.road.vehicles)),
                    other_crash_count=sum(int(v.crashed) for v in env.road.vehicles if v is not env.vehicle),
                    merge_s=merge_s, duration_s=seconds, safe_wait_s=wait_s,
                    speed_mismatch=mismatch, rear_peak_brake=peak_brake,
                    actual_gain_2s=gain_2s)
    finally:
        env.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("checkpoint", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--episodes", type=int, default=400)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--seed-start", type=int, default=5)
    p.add_argument("--no-shield", action="store_true")
    p.add_argument("--audit-probe", action="store_true", help="Measure the D bonus on the frozen policy trajectory")
    a = p.parse_args()
    cases = [(d, a.seed_start+i) for i in range(a.episodes) for d in ("high", "low")]
    with Pool(a.workers, initializer=setup, initargs=(a.checkpoint,)) as pool, a.output.open("w") as f:
        writer = None
        for row in pool.imap(partial(episode, shield=not a.no_shield, audit_probe=a.audit_probe), cases):
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            f.flush()
