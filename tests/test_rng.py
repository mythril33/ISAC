import numpy as np

from leoloc.rng import stream


def test_same_seed_and_name_give_the_same_numbers():
    np.testing.assert_array_equal(stream(1, "p5").normal(size=5), stream(1, "p5").normal(size=5))


def test_names_and_seeds_give_different_streams():
    a = stream(1, "p5").normal(size=5)
    assert not np.allclose(a, stream(1, "p6").normal(size=5))
    assert not np.allclose(a, stream(2, "p5").normal(size=5))


def test_a_stream_does_not_depend_on_other_experiments():
    alone = stream(1, "b").normal(size=5)
    other = stream(1, "a")
    other.normal(size=1000)  # consuming another experiment's stream changes nothing here
    np.testing.assert_array_equal(stream(1, "b").normal(size=5), alone)
