# Import libraries for numerical analysis,
# data processing, and visualization.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from main import calculate_cutoff


def main():

    # Define nominal circuit component values.
    resistance = 1000
    capacitance = 100e-9

    # Define component manufacturing tolerances.
    resistor_tolerance = 0.05
    capacitor_tolerance = 0.10

    # Number of randomized circuit configurations.
    num_trials = 10000

    # Create a reproducible random number generator.
    rng = np.random.default_rng(42)

    # Generate randomized resistor values within ±5%.
    resistances = rng.uniform(
        resistance * (1 - resistor_tolerance),
        resistance * (1 + resistor_tolerance),
        num_trials
    )

    # Generate randomized capacitor values within ±10%.
    capacitances = rng.uniform(
        capacitance * (1 - capacitor_tolerance),
        capacitance * (1 + capacitor_tolerance),
        num_trials
    )

    # Calculate the nominal cutoff frequency.
    nominal_cutoff = calculate_cutoff(
        resistance, capacitance
    )

    # Calculate cutoff frequencies for all 10,000 circuits.
    cutoff_frequencies = calculate_cutoff(
        resistances, capacitances
    )

    # Set an acceptable cutoff frequency deviation of ±5%.
    acceptance_tolerance = 0.05

    lower_limit = nominal_cutoff * (
        1 - acceptance_tolerance
    )

    upper_limit = nominal_cutoff * (
        1 + acceptance_tolerance
    )

    # Determine which circuits meet both specifications.
    passed = (
        (cutoff_frequencies >= lower_limit)
        & (cutoff_frequencies <= upper_limit)
    )

    # Calculate pass count, failure count, and estimated yield.
    passed_count = np.sum(passed)
    failed_count = num_trials - passed_count
    yield_percent = np.mean(passed) * 100

    # Calculate descriptive statistics.
    mean_cutoff = np.mean(cutoff_frequencies)
    std_cutoff = np.std(cutoff_frequencies)
    min_cutoff = np.min(cutoff_frequencies)
    max_cutoff = np.max(cutoff_frequencies)

    # Organize simulated component values and results.
    results = pd.DataFrame({
        "resistance_ohms": resistances,
        "capacitance_farads": capacitances,
        "cutoff_hz": cutoff_frequencies,
        "validation_pass": passed
    })

    # Create the reports directory if necessary.
    Path("reports").mkdir(exist_ok=True)

    # Export all randomized circuit configurations.
    results.to_csv(
        "reports/tolerance_results.csv",
        index=False
    )

    # Generate a statistical engineering report.
    report = (
        "COMPONENT TOLERANCE ANALYSIS\n"
        "=============================================\n"
        f"Monte Carlo trials: {num_trials}\n"
        f"Nominal cutoff: {nominal_cutoff:.2f} Hz\n"
        f"Lower specification: {lower_limit:.2f} Hz\n"
        f"Upper specification: {upper_limit:.2f} Hz\n"
        f"Mean cutoff: {mean_cutoff:.2f} Hz\n"
        f"Standard deviation: {std_cutoff:.2f} Hz\n"
        f"Minimum cutoff: {min_cutoff:.2f} Hz\n"
        f"Maximum cutoff: {max_cutoff:.2f} Hz\n"
        f"Passing circuits: {passed_count}\n"
        f"Failing circuits: {failed_count}\n"
        f"Estimated yield: {yield_percent:.2f}%\n"
    )

    # Display and save the report.
    print(report)

    Path("reports/tolerance_summary.txt").write_text(
        report,
        encoding="utf-8"
    )

    # Plot the distribution of cutoff frequencies.
    plt.figure(figsize=(10, 6))

    plt.hist(
        cutoff_frequencies,
        bins=60,
        color="steelblue",
        edgecolor="white"
    )

    # Mark the nominal cutoff frequency.
    plt.axvline(
        nominal_cutoff,
        color="black",
        linestyle="--",
        label="Nominal cutoff"
    )

    # Mark the engineering specification limits.
    plt.axvline(
        lower_limit,
        color="red",
        linestyle="--",
        label="Specification limits"
    )

    plt.axvline(
        upper_limit,
        color="red",
        linestyle="--"
    )

    plt.title(
        f"Monte Carlo Tolerance Analysis - "
        f"Yield: {yield_percent:.2f}%"
    )

    plt.xlabel("Cutoff Frequency (Hz)")
    plt.ylabel("Number of Circuits")
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    # Export the visualization.
    plt.savefig(
        "reports/tolerance_distribution.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    main()