"""How much of the waveform sent towards a target a receiver can explain with its reference.

This is the stored part of the detection model (``docs/c3/DETECTION_MODEL.md``). Per sensing
direction ``f(t) = a^H y(t)`` is the field towards the target and ``q(t)`` the field after an
ideal filter over the occupied band, ``(1 + rolloff)`` symbol rates wide. A receiver holds a
reference ``p(t)``, filtered in the same way, and explains the part ``kappa p`` of ``q``; the
rest ``e = q - kappa p`` is orthogonal to ``p``. Link budgets, recorded (noisy) references and
detection probabilities are computed afterwards from what :func:`sensing_record` returns.

Powers are in units of the element saturation power (one coherent beam of ``N`` saturated
elements has the illumination ``N**2``), frequencies in symbol rates.
"""

from dataclasses import dataclass

import numpy as np

from . import pa

N_BINS = 40  # bins of the stored spectra across the occupied band
MODEL_ERRORS_DB = (0.0, 0.5, 1.0)  # drive errors of the amplifier model with a wrong smoothness
_ROUNDING = 1e-24  # share of the power of q below which an unexplained part is rounding error


def _in_band(n: int, sps: float, rolloff: float):
    """Frequencies (symbol rates) of ``n`` samples and the mask of the occupied band."""
    f = np.fft.fftfreq(n, d=1.0 / sps)
    return f, np.abs(f) <= (1.0 + rolloff) / 2


def _bins(n: int, sps: float, rolloff: float, n_bins: int) -> np.ndarray:
    """Bin of every in-band line of ``n`` samples, in the order of :func:`_lines`.

    Line ``k`` is at ``k sps / n`` symbol rates. With integer ``k`` a line on the edge between two
    bins is recognised exactly; it belongs to the upper bin. The upper band edge belongs to the
    last bin.
    """
    _, keep = _in_band(n, sps, rolloff)
    line = np.fft.ifftshift(np.arange(n) - n // 2)[keep]
    band = (1.0 + rolloff) * n / sps  # width of the occupied band in lines
    return np.clip((2 * line + band) * n_bins // (2 * band), 0, n_bins - 1).astype(int)


def in_channel(wave: np.ndarray, sps: float, rolloff: float) -> np.ndarray:
    """Rows of ``wave`` after an ideal filter over the occupied band.

    The band is that of :func:`satisac.waveform.clip_and_filter`: ``(1 + rolloff)`` symbol rates,
    centred on the carrier, both edges included.
    """
    _, keep = _in_band(wave.shape[-1], sps, rolloff)
    return np.fft.ifft(np.fft.fft(wave, axis=-1) * keep, axis=-1)


def _lines(wave: np.ndarray, sps: float, rolloff: float) -> np.ndarray:
    """Spectral lines of the rows of ``wave`` inside the occupied band, in ``fftfreq`` order.

    Scaled so that the squared magnitudes of a row sum to the mean power of its in-channel part.
    """
    _, keep = _in_band(wave.shape[-1], sps, rolloff)
    return np.fft.fft(wave, axis=-1)[..., keep] / wave.shape[-1]


def _power(lines: np.ndarray) -> float:
    return float(np.sum(np.abs(lines) ** 2))


@dataclass(frozen=True)
class Split:
    """The part of ``q`` a reference explains; see :func:`split`."""

    eta: float
    kappa: complex
    xi: float


def _split_lines(q: np.ndarray, p: np.ndarray, n_symbols: float):
    """:func:`split` on spectral lines; also returns the lines of the unexplained part."""
    p_p, p_q = _power(p), _power(q)
    if p_p == 0.0 or p_q == 0.0:
        raise ValueError("the reference and the waveform must have power")
    kappa = complex(np.vdot(p, q) / p_p)
    e = q - kappa * p
    p_e = _power(e)
    xi = 0.0
    if p_e > _ROUNDING * p_q:
        xi = n_symbols * float(np.sum(np.abs(p) ** 2 * np.abs(e) ** 2)) / (p_p * p_e)
    return Split(max(0.0, 1.0 - p_e / p_q), kappa, xi), e


def split(q: np.ndarray, p: np.ndarray, sps: float) -> Split:
    """Split the waveform ``q`` into ``kappa p`` and an unexplained part ``e`` orthogonal to ``p``.

    ``q`` and ``p`` are one-dimensional, sampled at ``sps`` samples per symbol and treated as
    periodic. No filter is applied here (see :func:`in_channel`).

    - ``kappa = <p, q> / |p|^2``: complex gain of the reference in ``q`` (least squares);
    - ``eta = |<p, q>|^2 / (|p|^2 |q|^2) = 1 - |e|^2 / |q|^2``: coherence, the share of the power
      of ``q`` that the reference explains;
    - ``xi = R_s integral S_p S_e df / (P_p P_e)``: spectral overlap of the unexplained part with
      the reference, ``R_s`` the symbol rate, ``S`` the power spectral densities and ``P`` their
      integrals. It is 1 if both spectra are flat over one symbol rate. The densities are the
      periodograms of the block, without smoothing: ``xi`` is then exactly the mean over all
      circular delays of ``|<p(t - tau), e(t)>|^2``, multiplied by the number of symbols and
      divided by ``|p|^2 |e|^2``. If ``q`` is explained up to rounding errors, ``xi`` is undefined
      and returned as 0.

    The mean over all delays is a diagnostic of the block. It is not what a correlator sees at the
    delay of a target: the mean includes the delays within a few symbols of zero, at which ``e``
    can still be correlated with ``p`` (constant-envelope signals and their amplifier inputs),
    and it scatters from block to block. The detection formula takes the overlap from binned
    spectra instead (:func:`satisac.post.detection.unexplained_overlap`).
    """
    n = q.shape[-1]
    return _split_lines(np.fft.fft(q) / n, np.fft.fft(p) / n, n / sps)[0]


def alternative_model(amp) -> pa.Rapp:
    """Rapp model whose smoothness is not that of ``amp``.

    It is 3 for an amplifier with ``s = 2``, and 2 for every other amplifier.
    """
    return pa.Rapp(3.0 if isinstance(amp, pa.Rapp) and amp.p == 2.0 else 2.0)


def _fit(q: np.ndarray, streams: np.ndarray) -> np.ndarray:
    """Least-squares combination of the rows of ``streams`` closest to ``q``."""
    return np.linalg.lstsq(streams.T, q, rcond=None)[0] @ streams


def sensing_record(
    scn,
    x_t: np.ndarray,
    f_t: np.ndarray,
    user_waves: np.ndarray,
    stream_waves: np.ndarray | None = None,
    sps: float = 8,
    rolloff: float = 0.25,
    n_bins: int = N_BINS,
) -> dict:
    """What the detection model needs to know of one waveform, as plain numbers and lists.

    ``x_t`` (N, L sps) are the amplifier inputs, ``f_t`` (T, L sps) the fields ``a^H y`` towards
    the sensing directions, ``user_waves`` (K, L sps) the pulse-shaped user symbol streams and
    ``stream_waves`` (S, L sps) all pulse-shaped streams, users and sensing; without it the
    user streams are all there are (as for a constant-envelope design).

    The record holds ``"bin_edges"`` (``n_bins + 1`` values in symbol rates, across the occupied
    band), ``"n_symbols"``, ``"alternative_smoothness"`` and ``"directions"``, a list with one
    entry per sensing direction:

    - ``"illum_total"``: mean ``|f|^2``, all frequencies;
    - ``"i_ch"``: mean ``|q|^2``, the in-channel illumination;
    - ``"spectrum"``: power of ``q`` in each bin; the bins sum to ``i_ch``;
    - ``"references"``: for every reference ``"eta"`` and ``"xi"`` (:func:`split`; ``"xi"`` is a
      diagnostic of the block and does not enter the detection formula) and the binned
      powers ``"explained"`` (of ``kappa p``) and ``"unexplained"`` (of ``e``). Their sums are
      ``eta i_ch`` and ``(1 - eta) i_ch``. In a single bin the two need not add up to
      ``"spectrum"``: ``e`` and ``p`` are orthogonal over the whole band, not in every bin.

    References (all filtered like ``q``):

    - ``"R1u"``: least-squares combination of the user streams, one complex gain per stream. For
      a constant-envelope design what it leaves is mainly the symbol-level design, not
      amplifier distortion;
    - ``"R1s"``: the same with all streams;
    - ``"R1x"``: ``a^H x(t)``, the amplifier inputs towards the target;
    - ``"R2"``: ``a^H A(x(t))`` with the amplifier model of the scenario;
    - ``"R2a_0.0dB"``, ``"R2a_0.5dB"``, ``"R2a_1.0dB"``: the same with the Rapp model of
      :func:`alternative_model`, whose input is taken too high by that many decibels.

    The actual output as its own reference (R3) has ``eta = 1`` and is not stored. The fits of
    R1u and R1s have as many free gains as streams, so they explain by chance a share of about
    (streams) / (occupied band times ``n_symbols``) of what is unexplained.
    """
    a = scn.a_target.conj()
    width = 1.0 + rolloff
    bins = _bins(x_t.shape[-1], sps, rolloff, n_bins)
    n_symbols = x_t.shape[-1] / sps

    def binned(lines):
        return np.bincount(bins, np.abs(lines) ** 2, n_bins).tolist()

    alt = alternative_model(scn.amp)
    beams = {"R1x": a @ x_t, "R2": a @ pa.amplify(scn.amp, x_t)}
    for err_db in MODEL_ERRORS_DB:
        beams[f"R2a_{err_db:.1f}dB"] = a @ pa.amplify(alt, 10.0 ** (err_db / 20.0) * x_t)
    beams = {name: _lines(wave, sps, rolloff) for name, wave in beams.items()}
    users = _lines(user_waves, sps, rolloff)
    streams = users if stream_waves is None else _lines(stream_waves, sps, rolloff)

    directions = []
    for t, q in enumerate(_lines(f_t, sps, rolloff)):
        refs = {"R1u": _fit(q, users), "R1s": _fit(q, streams)}
        refs |= {name: lines[t] for name, lines in beams.items()}
        stored = {}
        for name, p in refs.items():
            part, e = _split_lines(q, p, n_symbols)
            stored[name] = {
                "eta": part.eta,
                "xi": part.xi,
                "explained": binned(part.kappa * p),
                "unexplained": binned(e),
            }
        directions.append(
            {
                "illum_total": float(np.mean(np.abs(f_t[t]) ** 2)),
                "i_ch": _power(q),
                "spectrum": binned(q),
                "references": stored,
            }
        )
    return {
        "bin_edges": (width * (np.arange(n_bins + 1) / n_bins - 0.5)).tolist(),
        "n_symbols": int(round(n_symbols)),
        "alternative_smoothness": float(alt.p),
        "directions": directions,
    }
