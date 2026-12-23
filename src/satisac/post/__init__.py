"""Post-processing of stored result records.

Nothing here takes part in the computation of a stored record, and the result cache of
``scripts/c3_experiments.py`` does not depend on it: a change in this subpackage must not require
a rerun of the experiments. No other module of the package may therefore import it.
"""
