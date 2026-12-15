# Import libraries for numerical calculations,
# data processing, and visualization.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# Import functions from our existing Python modules.
from main import calculate_cutoff, calculate_response
from ltspice_parser import parse_ltspice


def main():

    # Define the circuit component values.
    resistance = 1000
    capacitance = 100e-9

    # Import actual LTspice simulation data.
    simulation = parse_ltspice("data/rc_lowpass.txt")

    # Extract the frequencies, gain, and phase values.
    frequencies = simulation["frequency_hz"].to_numpy()
    simulated_gain = simulation["gain_db"].to_numpy()
    simulated_phase = simulation["phase_deg"].to_numpy()

    # Calculate the theoretical circuit response at
    # the exact same frequencies used by LTspice.
    response = calculate_response(
        frequencies, resistance, capacitance
    )

    # Convert the theoretical response into gain and phase.
    theoretical_gain = 20 * np.log10(np.abs(response))
    theoretical_phase = np.angle(response, deg=True)

    # Calculate absolute errors at every frequency.
    gain_error = np.abs(
        simulated_gain - theoretical_gain
    )

    phase_error = np.abs(
        simulated_phase - theoretical_phase
    )

    # Calculate statistical error measurements.
    mean_gain_error = np.mean(gain_error)
    max_gain_error = np.max(gain_error)

    mean_phase_error = np.mean(phase_error)
    max_phase_error = np.max(phase_error)

    # Calculate the theoretical cutoff frequency.
    theoretical_cutoff = calculate_cutoff(
        resistance, capacitance
    )

    # Define the -3.01 dB cutoff threshold.
    target_db = 20 * np.log10(1 / np.sqrt(2))

    # Ensure the simulation contains the cutoff threshold.
    if not simulated_gain.min() <= target_db <= simulated_gain.max():
        raise ValueError("Cutoff is outside the simulated frequency range")

    # Estimate the cutoff from LTspice simulation data
    # using logarithmic interpolation.
    simulated_cutoff = np.exp(
        np.interp(
            target_db,
            simulated_gain[::-1],
            np.log(frequencies[::-1])
        )
    )

    # Calculate the cutoff frequency percentage error.
    cutoff_error = (
        abs(simulated_cutoff - theoretical_cutoff)
        / theoretical_cutoff
    ) * 100

    # Define engineering acceptance tolerances.
    gain_tolerance = 0.1
    phase_tolerance = 1.0
    cutoff_tolerance = 1.0

    # Check whether all measurements meet our tolerances.
    passed = (
        max_gain_error <= gain_tolerance
        and max_phase_error <= phase_tolerance
        and cutoff_error <= cutoff_tolerance
    )

    # Create a detailed comparison table.
    results = pd.DataFrame({
        "frequency_hz": frequencies,
        "simulated_gain_db": simulated_gain,
        "theoretical_gain_db": theoretical_gain,
        "gain_error_db": gain_error,
        "simulated_phase_deg": simulated_phase,
        "theoretical_phase_deg": theoretical_phase,
        "phase_error_deg": phase_error
    })

    # Create the output directory if necessary.
    Path("reports").mkdir(exist_ok=True)

    # Export the comparison data.
    results.to_csv(
        "reports/validation_results.csv",
        index=False
    )

    # Generate a formatted engineering validation report.
    report = (
        "ELECTRICAL VALIDATION REPORT\n"
        "=============================================\n"
        f"Frequency samples: {len(frequencies)}\n"
        f"Theoretical cutoff: {theoretical_cutoff:.6f} Hz\n"
        f"Simulated cutoff: {simulated_cutoff:.6f} Hz\n"
        f"Cutoff error: {cutoff_error:.8f}%\n"
        f"Mean gain error: {mean_gain_error:.10e} dB\n"
        f"Maximum gain error: {max_gain_error:.10e} dB\n"
        f"Mean phase error: {mean_phase_error:.10e} degrees\n"
        f"Maximum phase error: {max_phase_error:.10e} degrees\n"
        f"Validation: {'PASS' if passed else 'FAIL'}\n"
    )

    # Display and save the engineering report.
    print(report)

    Path("reports/validation_summary.txt").write_text(
        report,
        encoding="utf-8"
    )

    # Create two graphs for magnitude and phase.
    fig, axes = plt.subplots(
        2, 1, figsize=(10, 8), sharex=True
    )

    # Plot theoretical and simulated voltage gain.
    axes[0].semilogx(
        frequencies,
        theoretical_gain,
        label="Theoretical"
    )

    axes[0].semilogx(
        frequencies,
        simulated_gain,
        "--",
        label="LTspice"
    )

    axes[0].set_title("Frequency Response Validation")
    axes[0].set_ylabel("Gain (dB)")
    axes[0].grid(True, which="both")
    axes[0].legend()

    # Plot theoretical and simulated phase response.
    axes[1].semilogx(
        frequencies,
        theoretical_phase,
        label="Theoretical"
    )

    axes[1].semilogx(
        frequencies,
        simulated_phase,
        "--",
        label="LTspice"
    )

    axes[1].set_xlabel("Frequency (Hz)")
    axes[1].set_ylabel("Phase (degrees)")
    axes[1].grid(True, which="both")
    axes[1].legend()

    # Adjust formatting and save the final graphs.
    plt.tight_layout()

    plt.savefig(
        "reports/validation_bode.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    main()