# Import libraries for numerical calculations,
# data organization, and graph generation.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Import Path for managing files and directories.
from pathlib import Path


def calculate_cutoff(resistance, capacitance):
    """Calculate the theoretical RC cutoff frequency."""

    # RC low-pass filter cutoff formula:
    # fc = 1 / (2 * pi * R * C)
    return 1 / (2 * np.pi * resistance * capacitance)


def calculate_response(frequencies, resistance, capacitance):
    """Calculate the complex frequency response."""

    # Convert frequency in Hz to angular frequency in rad/s.
    omega = 2 * np.pi * frequencies

    # Calculate the RC low-pass filter transfer function.
    # The imaginary component represents phase behavior.
    response = 1 / (1 + 1j * omega * resistance * capacitance)

    return response


def main():
    # Define circuit component values in ohms and farads.
    resistance = 1000
    capacitance = 100e-9

    # Generate 1,000 logarithmically spaced frequency
    # samples ranging from 10 Hz to 1 MHz.
    frequencies = np.logspace(1, 6, 1000)

    # Calculate the theoretical cutoff frequency.
    theoretical_cutoff = calculate_cutoff(
        resistance, capacitance
    )

    # Evaluate the transfer function at every frequency.
    response = calculate_response(
        frequencies, resistance, capacitance
    )

    # Convert the magnitude of the complex response
    # into decibels.
    gain_db = 20 * np.log10(np.abs(response))

    # Extract the phase angle in degrees.
    phase_deg = np.angle(response, deg=True)

    # Calculate the cutoff gain, approximately -3.01 dB.
    target_db = 20 * np.log10(1 / np.sqrt(2))

    # Estimate the cutoff frequency using interpolation.
    # Reverse the arrays because np.interp requires
    # its reference values to be increasing.
    # Interpolate on a logarithmic frequency scale.
    estimated_cutoff = np.exp(
        np.interp(
            target_db,
            gain_db[::-1],
            np.log(frequencies[::-1])
        )
    )

    # Calculate the percentage difference between
    # the numerical estimate and theoretical cutoff.
    percent_error = (
        abs(estimated_cutoff - theoretical_cutoff)
        / theoretical_cutoff
    ) * 100

    # Organize frequency, gain, and phase measurements
    # into a structured pandas DataFrame.
    results = pd.DataFrame({
        "frequency_hz": frequencies,
        "gain_db": gain_db,
        "phase_deg": phase_deg
    })

    # Create the reports directory if it does not exist.
    Path("reports").mkdir(exist_ok=True)

    # Export the frequency response data to a CSV file.
    results.to_csv(
        "reports/frequency_response.csv",
        index=False
    )

    # Display a formatted electrical characterization report.
    print("\nELECTRICAL CHARACTERIZATION REPORT")
    print("=" * 45)
    print(f"Resistance: {resistance} ohms")
    print(f"Capacitance: {capacitance * 1e9:.2f} nF")
    print(f"Frequency samples: {len(frequencies)}")
    print(f"Theoretical cutoff: {theoretical_cutoff:.2f} Hz")
    print(f"Estimated cutoff: {estimated_cutoff:.2f} Hz")
    print(f"Percentage error: {percent_error:.6f}%")

    # Determine whether the numerical estimate falls
    # within the specified 1% error tolerance.
    if percent_error <= 1:
        print("Validation: PASS")
    else:
        print("Validation: FAIL")

    # Create a figure for the Bode magnitude plot.
    plt.figure(figsize=(10, 5))

    # Plot gain against frequency on a logarithmic x-axis.
    plt.semilogx(frequencies, gain_db)

    # Mark the theoretical cutoff frequency.
    plt.axvline(
        theoretical_cutoff,
        linestyle="--",
        label="Theoretical cutoff"
    )

    # Mark the -3.01 dB cutoff threshold.
    plt.axhline(target_db, linestyle="--")

    # Add graph labels and formatting.
    plt.title("RC Low-Pass Filter Frequency Response")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Gain (dB)")
    plt.grid(True, which="both")
    plt.legend()
    plt.tight_layout()

    # Save the graph as a high-resolution image.
    plt.savefig("reports/bode_magnitude.png", dpi=300)

    # Display the completed graph.
    plt.show()


# Execute main() when this file is run directly.
if __name__ == "__main__":
    main()