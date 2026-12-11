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


def test_stream_key_is_pinned():
    # Values computed once. They would change if the key were derived differently, for example
    # with Python's hash(), which is salted per process and would break run-to-run repeatability.
    state = stream(1, "p5").bit_generator.seed_seq.generate_state(2)
    assert state.tolist() == [1761367940, 1550830110]
    # This one also depends on numpy's normal() algorithm; a numpy stream change shows up here.
    assert stream(1, "p5").normal() == -0.8769086496947421
