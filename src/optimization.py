# Import libraries for numerical analysis,
# data organization, and visualization.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from main import calculate_cutoff


def main():

    # Define nominal circuit component values.
    resistance = 1000
    capacitance = 100e-9

    # Define the component tolerances to investigate.
    resistor_tolerances = [0.01, 0.02, 0.05]
    capacitor_tolerances = [0.01, 0.05, 0.10]

    # Number of simulations for each combination.
    num_trials = 10000

    # Calculate the nominal cutoff frequency.
    nominal_cutoff = calculate_cutoff(
        resistance, capacitance
    )

    # Define acceptable cutoff frequency limits.
    lower_limit = nominal_cutoff * 0.95
    upper_limit = nominal_cutoff * 1.05

    # Generate reproducible random samples.
    rng = np.random.default_rng(42)

    # Use the same normalized samples for each design
    # so that tolerance combinations are comparable.
    resistor_samples = rng.uniform(-1, 1, num_trials)
    capacitor_samples = rng.uniform(-1, 1, num_trials)

    # Store results from every tolerance combination.
    results = []

    # Evaluate all nine component combinations.
    for r_tol in resistor_tolerances:

        for c_tol in capacitor_tolerances:

            # Calculate randomized component values.
            resistances = resistance * (
                1 + resistor_samples * r_tol
            )

            capacitances = capacitance * (
                1 + capacitor_samples * c_tol
            )

            # Calculate the cutoff frequency of each circuit.
            cutoffs = calculate_cutoff(
                resistances, capacitances
            )

            # Check whether each circuit meets specifications.
            passed = (
                (cutoffs >= lower_limit)
                & (cutoffs <= upper_limit)
            )

            # Calculate estimated yield and variation.
            yield_percent = np.mean(passed) * 100
            std_cutoff = np.std(cutoffs)

            # Store the results for this combination.
            results.append({
                "resistor_tolerance_pct": r_tol * 100,
                "capacitor_tolerance_pct": c_tol * 100,
                "trials": num_trials,
                "passing_circuits": np.sum(passed),
                "yield_pct": yield_percent,
                "mean_cutoff_hz": np.mean(cutoffs),
                "std_cutoff_hz": std_cutoff
            })

    # Convert the results into a structured table.
    df = pd.DataFrame(results)

    # Rank designs by estimated yield and variability.
    df = df.sort_values(
        ["yield_pct", "std_cutoff_hz"],
        ascending=[False, True]
    )

    # Identify the original component configuration.
    baseline = df[
        (df["resistor_tolerance_pct"] == 5)
        & (df["capacitor_tolerance_pct"] == 10)
    ].iloc[0]

    # Identify the highest-ranked configuration.
    best = df.iloc[0]

    # Calculate the improvement in percentage points.
    improvement = (
        best["yield_pct"] - baseline["yield_pct"]
    )

    # Create the reports directory if necessary.
    Path("reports").mkdir(exist_ok=True)

    # Export all design comparison results.
    df.to_csv(
        "reports/optimization_results.csv",
        index=False
    )

    # Create a summary of the optimization results.
    report = (
        "CIRCUIT DESIGN OPTIMIZATION REPORT\n"
        "=============================================\n"
        f"Design combinations: {len(df)}\n"
        f"Total trials: {len(df) * num_trials}\n"
        f"Baseline yield: {baseline['yield_pct']:.2f}%\n"
        f"Optimized yield: {best['yield_pct']:.2f}%\n"
        f"Yield improvement: {improvement:.2f} percentage points\n"
        f"Best resistor tolerance: "
        f"{best['resistor_tolerance_pct']:.0f}%\n"
        f"Best capacitor tolerance: "
        f"{best['capacitor_tolerance_pct']:.0f}%\n"
    )

    # Display the results and save the summary.
    print(df.to_string(index=False))
    print()
    print(report)

    Path("reports/optimization_summary.txt").write_text(
        report,
        encoding="utf-8"
    )

    # Create a comparison matrix for visualization.
    matrix = df.pivot(
        index="resistor_tolerance_pct",
        columns="capacitor_tolerance_pct",
        values="yield_pct"
    )

    # Generate a heatmap of estimated circuit yield.
    fig, ax = plt.subplots(figsize=(8, 6))

    image = ax.imshow(
        matrix.to_numpy(),
        cmap="RdYlGn",
        vmin=0,
        vmax=100
    )

    # Label the component tolerance combinations.
    ax.set_xticks(range(len(matrix.columns)))
    ax.set_xticklabels(matrix.columns)

    ax.set_yticks(range(len(matrix.index)))
    ax.set_yticklabels(matrix.index)

    # Display the yield percentage inside each cell.
    for i in range(len(matrix.index)):
        for j in range(len(matrix.columns)):

            ax.text(
                j,
                i,
                f"{matrix.iloc[i, j]:.2f}%",
                ha="center",
                va="center"
            )

    ax.set_xlabel("Capacitor Tolerance (%)")
    ax.set_ylabel("Resistor Tolerance (%)")
    ax.set_title("Circuit Yield Optimization")

    fig.colorbar(image, ax=ax, label="Estimated Yield (%)")

    plt.tight_layout()

    # Export the heatmap.
    plt.savefig(
        "reports/optimization_heatmap.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    main()