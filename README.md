# Electrical Characterization Toolkit

A Python-based electrical characterization and design
optimization toolkit integrating LTspice simulation,
numerical analysis, statistical modeling, and automated
software testing.

## Project Overview

This project automates the characterization and validation
of RC low-pass filters by comparing LTspice simulation
results against analytical circuit models. It also uses
Monte Carlo analysis to investigate component variability
and optimize estimated circuit yield.

## Technologies

- Python
- LTspice
- NumPy
- pandas
- Matplotlib
- pytest
- Git

## Key Results

| Metric | Result |
|---|---:|
| LTspice frequency samples | 1,001 |
| Cutoff frequency error | 0.001532% |
| Monte Carlo optimization trials | 90,000 |
| Component tolerance combinations | 9 |
| Baseline estimated yield | 49.88% |
| Optimized estimated yield | 100% |
| Yield improvement | 50.12 percentage points |
| Cutoff variability reduction | 87.46% |
| Automated tests passed | 10/10 |

## Electrical Validation

The toolkit compares simulated voltage gain and phase
against analytical RC transfer functions across a
frequency range of 10 Hz to 1 MHz.

![Frequency Response Validation](reports/validation_bode.png)

## Monte Carlo Tolerance Analysis

The toolkit evaluates 10,000 randomized component
configurations to quantify the effects of resistor and
capacitor manufacturing tolerances on cutoff frequency.

![Tolerance Distribution](reports/tolerance_distribution.png)

## Design Optimization

Nine component tolerance combinations were evaluated
using 90,000 Monte Carlo trials.

Reducing resistor and capacitor tolerances to 1%
increased estimated circuit yield from 49.88% to 100%
and reduced cutoff frequency variability by 87.46%.

![Optimization Heatmap](reports/optimization_heatmap.png)

## Project Structure

```text
electrical-characterization-toolkit/
    src/
        main.py
        ltspice_parser.py
        validation.py
        tolerance_analysis.py
        optimization.py
    simulations/
        rc_lowpass.cir
    data/
        rc_lowpass.txt
    tests/
        test_characterization.py
    reports/
    requirements.txt
    README.md
```

## Installation

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run analytical circuit characterization:

```bash
python src/main.py
```

Process LTspice simulation data:

```bash
python src/ltspice_parser.py
```

Validate simulation results:

```bash
python src/validation.py
```

Run statistical tolerance analysis:

```bash
python src/tolerance_analysis.py
```

Optimize component tolerances:

```bash
python src/optimization.py
```

Close each graph window before running the next command.

## Automated Testing

```bash
python -m pytest -v
```

All 10 automated tests passed, covering circuit
calculations, frequency response, component scaling,
and LTspice data parsing.

## Limitations

Results are based on ideal circuit simulations and
independent, uniformly distributed component tolerances.
Estimated yield does not represent measured manufacturing
yield. Component cost and environmental effects are not
included in the optimization model.

## Future Improvements

- Automated LTspice execution
- Additional circuit topologies
- Physical circuit measurement integration
- Temperature-dependent component modeling
- Cost-aware design optimization
- Expanded automated test coverage