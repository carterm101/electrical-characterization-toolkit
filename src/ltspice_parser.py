# Import libraries for data processing and file handling.
import pandas as pd
from pathlib import Path


def parse_ltspice(file_path):
    """Convert LTspice AC simulation exports into numerical data."""

    # Create empty lists to store electrical measurements.
    frequencies = []
    gains = []
    phases = []

    # Read the exported simulation file.
    # Support common Windows and LTspice text encodings.
    raw_data = Path(file_path).read_bytes()

    if raw_data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw_data.decode("utf-16")
    else:
        try:
            text = raw_data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_data.decode("cp1252")

    # Split the file into individual lines.
    lines = text.splitlines()

    # Skip the first line because it contains column headers.
    for line in lines[1:]:

        # Ignore empty lines.
        if not line.strip():
            continue

        # Separate frequency from the combined gain/phase string.
        frequency, response = line.strip().split(maxsplit=1)

        # Remove parentheses and electrical unit symbols.
        response = response.replace("(", "")
        response = response.replace(")", "")
        response = response.replace("dB", "")
        response = response.replace("°", "")

        # Separate magnitude and phase measurements.
        gain, phase = response.split(",")

        # Convert strings into numerical values.
        frequencies.append(float(frequency))
        gains.append(float(gain))
        phases.append(float(phase))

    # Organize the processed data into a DataFrame.
    results = pd.DataFrame({
        "frequency_hz": frequencies,
        "gain_db": gains,
        "phase_deg": phases
    })

    return results


# Test the parser when this file is executed directly.
if __name__ == "__main__":

    # Import the LTspice simulation results.
    results = parse_ltspice("data/rc_lowpass.txt")

    # Display the first five processed measurements.
    print(results.head())

    # Display the total number of imported measurements.
    print(f"\nImported samples: {len(results)}")

    # Export the cleaned simulation data.
    results.to_csv(
        "reports/ltspice_processed.csv",
        index=False
    )

    print("Data export successful")