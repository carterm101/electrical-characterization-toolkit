# Import libraries for numerical calculations,
# automated testing, and file management.
import numpy as np
import pytest
import sys

from pathlib import Path

# Allow Python to import functions from the src folder.
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from main import calculate_cutoff, calculate_response
from ltspice_parser import parse_ltspice


def test_cutoff_frequency():
    """Verify the theoretical RC cutoff frequency."""

    result = calculate_cutoff(1000, 100e-9)

    assert result == pytest.approx(1591.549431)


def test_low_frequency_gain():
    """Verify unity gain at zero frequency."""

    response = calculate_response(
        np.array([0]), 1000, 100e-9
    )

    assert np.abs(response[0]) == pytest.approx(1.0)


def test_cutoff_gain():
    """Verify the expected -3.01 dB cutoff gain."""

    cutoff = calculate_cutoff(1000, 100e-9)

    response = calculate_response(
        np.array([cutoff]), 1000, 100e-9
    )

    gain_db = 20 * np.log10(np.abs(response[0]))

    assert gain_db == pytest.approx(-3.010299957)


def test_cutoff_phase():
    """Verify the expected -45 degree phase shift."""

    cutoff = calculate_cutoff(1000, 100e-9)

    response = calculate_response(
        np.array([cutoff]), 1000, 100e-9
    )

    phase = np.angle(response[0], deg=True)

    assert phase == pytest.approx(-45)


def test_high_frequency_attenuation():
    """Verify attenuation at high frequencies."""

    response = calculate_response(
        np.array([1e6]), 1000, 100e-9
    )

    gain_db = 20 * np.log10(np.abs(response[0]))

    assert gain_db < -50


def test_resistance_scaling():
    """Verify that doubling resistance halves cutoff."""

    original = calculate_cutoff(1000, 100e-9)
    modified = calculate_cutoff(2000, 100e-9)

    assert modified == pytest.approx(original / 2)


def test_capacitance_scaling():
    """Verify that doubling capacitance halves cutoff."""

    original = calculate_cutoff(1000, 100e-9)
    modified = calculate_cutoff(1000, 200e-9)

    assert modified == pytest.approx(original / 2)


def test_vectorized_response():
    """Verify that every frequency produces a result."""

    frequencies = np.logspace(1, 6, 1000)

    response = calculate_response(
        frequencies, 1000, 100e-9
    )

    assert len(response) == 1000


def test_ltspice_parser(tmp_path):
    """Verify that LTspice data is parsed correctly."""

    # Create a temporary file with sample simulation data.
    sample_file = tmp_path / "sample.txt"

    sample_file.write_text(
        "Freq.\tV(out)\n"
        "1000\t(-1.445dB,-32.14°)\n"
        "2000\t(-4.115dB,-51.49°)\n",
        encoding="utf-8"
    )

    # Process the sample data using our existing parser.
    results = parse_ltspice(sample_file)

    # Check that the extracted measurements are correct.
    assert len(results) == 2

    assert results["frequency_hz"].iloc[0] == 1000

    assert results["gain_db"].iloc[0] == pytest.approx(
        -1.445
    )

    assert results["phase_deg"].iloc[0] == pytest.approx(
        -32.14
    )


def test_ltspice_sample_count():
    """Verify the actual LTspice simulation export."""

    # Locate the original simulation data.
    project_root = Path(__file__).resolve().parents[1]
    data_file = project_root / "data" / "rc_lowpass.txt"

    results = parse_ltspice(data_file)

    # Verify the sample count and frequency range.
    assert len(results) == 1001

    assert results["frequency_hz"].iloc[0] == pytest.approx(
        10
    )

    assert results["frequency_hz"].iloc[-1] == pytest.approx(
        1e6
    )