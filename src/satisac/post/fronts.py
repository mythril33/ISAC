"""How a front of stored designs is read.

A design made for a SINDR target serves every lower target as well: its users receive more than
asked. Where a rule on the signal quality binds, such a design can illuminate more than the one
made for the lower target, because a larger wanted signal lowers the relative error and lets the
array radiate more. A front that is to say what a design family reaches at a target therefore
takes, at each target, the admissible design that illuminates most among those made for this
target and for all higher ones. Nothing is computed anew: the choice is made among stored records.
"""

from __future__ import annotations

from collections.abc import Sequence


def sources(
    targets: Sequence[float], values: Sequence[float], admissible: Sequence[bool]
) -> list[int]:
    """For each entry the index of the entry its front value is taken from.

    ``targets`` are the SINDR targets the designs were made for (any order), ``values`` their
    illuminations (linear or dB, the same for all) and ``admissible`` whether a design meets its
    own target and every rule as measured. An entry takes the admissible entry with the largest
    value among those with its own or a higher target; of equal values the one with the lowest
    target, so that an entry keeps its own design unless another one is strictly better.

    Nothing is ever read lower than it was computed: an entry whose own design is not admissible
    keeps it, and with it whatever marks that miss, unless an admissible design above it has a
    strictly larger value. Among the admissible entries the values taken do not rise with the
    target.
    """
    if not len(targets) == len(values) == len(admissible):
        raise ValueError("targets, values and admissible must have the same length")
    order = sorted(range(len(targets)), key=lambda i: targets[i], reverse=True)
    out = list(range(len(targets)))
    best = None  # the admissible entry with the largest value so far, coming from the top
    for i in order:
        # ">=": coming from above, an equal value at a lower target replaces the higher one
        if admissible[i] and (best is None or values[i] >= values[best]):
            best = i
        if best is not None and (admissible[i] or values[best] > values[i]):
            out[i] = best
    return out
