"""Independent, reproducible random streams: one per named experiment.

A stream depends only on the base seed and the experiment name, so adding, removing or
reordering experiments never changes the random numbers of another experiment.
"""

import hashlib

import numpy as np


def stream(base_seed: int, name: str) -> np.random.Generator:
    """Random generator for experiment ``name`` under ``base_seed``."""
    key = int.from_bytes(hashlib.sha256(name.encode("utf-8")).digest()[:8], "little")
    return np.random.default_rng(np.random.SeedSequence(entropy=base_seed, spawn_key=(key,)))
