"""Analogue Monte Carlo transport in a homogeneous plane-parallel slab."""

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Budget:
    direct: int
    scattered: int
    reflected: int
    absorbed: int

    @property
    def packets(self):
        return self.direct + self.scattered + self.reflected + self.absorbed

    def fractions(self):
        return (
            np.array([self.direct, self.scattered, self.reflected, self.absorbed])
            / self.packets
        )


def slab(tau, albedo, packets, *, seed=42, limit=10000):
    """Illuminate the near face at normal incidence. The direction cosine points inwards."""
    if not (np.isfinite(tau) and tau >= 0 and 0 <= albedo <= 1):
        raise ValueError("Check optical thickness and single-scattering albedo")
    if not isinstance(packets, int) or packets <= 0 or limit < 1:
        raise ValueError("Positive packet count and interaction limit required")
    rng = np.random.default_rng(seed)
    depth = np.zeros(packets)
    mu = np.ones(packets)
    direct = scattered = reflected = absorbed = 0
    if tau == 0:
        return Budget(packets, 0, 0, 0)
    for event in range(limit):
        destination = depth + mu * rng.exponential(size=depth.size)
        far = destination >= tau
        near = destination <= 0
        if event == 0:
            direct = int(far.sum())
        else:
            scattered += int(far.sum())
        reflected += int(near.sum())
        interior = destination[~(far | near)]
        survives = rng.random(interior.size) < albedo
        absorbed += int(interior.size - survives.sum())
        depth = interior[survives]
        if not len(depth):
            result = Budget(direct, scattered, reflected, absorbed)
            if result.packets != packets:
                raise RuntimeError("Packet budget failed")
            return result
        mu = rng.uniform(-1, 1, len(depth))
    raise RuntimeError("Unresolved packet histories. Increase the interaction limit.")


def binomial_se(p, n):
    if n <= 0 or not 0 <= p <= 1:
        raise ValueError("Invalid probability or sample size")
    return np.sqrt(p * (1 - p) / n)
