"""Position-based merge reversal monitor; no action/state/RNG mutation.

A reversal is a return to y>=4.8 m after moving to y<=4.5 m in
x in [630,700), before upstream merge completion. Sampled at 2 Hz.
Risk is a conservative proxy, not proof that a reversal was necessary.
"""
from dataclasses import dataclass

@dataclass
class ReversalMonitor:
    active: bool = False
    risk_seen: bool = False
    attempts: int = 0
    reversals: int = 0
    risk_exempt_reversals: int = 0
    penalizable_reversals: int = 0
    risk_attempts: int = 0

    def observe(self, x, y, merged, risky):
        event = 0
        if merged or not 630 <= x < 700:
            self.active = False
            self.risk_seen = False
            return event
        if not self.active and y <= 4.5:
            self.active = True
            self.attempts += 1
            self.risk_seen = False
        if self.active:
            if risky and not self.risk_seen:
                self.risk_attempts += 1
            self.risk_seen |= risky
            if y >= 4.8:
                self.reversals += 1
                if self.risk_seen:
                    self.risk_exempt_reversals += 1
                else:
                    self.penalizable_reversals += 1
                    event = 1
                self.active = False
                self.risk_seen = False
        return event

    def update(self, env):
        ego = env.vehicle
        cars = [v for v in env.road.vehicles if v is not ego and v.lane_index[0] in ('a','b','c') and v.lane_index[2] == 0]
        risky = False
        for v in cars:
            dx = float(v.position[0]-ego.position[0])
            gap = abs(dx)-(v.LENGTH+ego.LENGTH)/2
            closing = float(ego.velocity[0]-v.velocity[0]) if dx >= 0 else float(v.velocity[0]-ego.velocity[0])
            follower_speed = float(ego.velocity[0]) if dx >= 0 else float(v.velocity[0])
            if gap < max(2., max(0.,follower_speed)*1.) or (closing > 0 and gap/closing < 3.):
                risky = True
                break
        return self.observe(float(ego.position[0]),float(ego.position[1]),env.have_changed,risky)

    def metrics(self):
        return {f'reversal_{name}':getattr(self,name) for name in (
            'attempts','reversals','risk_exempt_reversals','penalizable_reversals','risk_attempts')}
