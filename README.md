# ASK Modulation and Demodulation Using Python

**[Developer portfolio](https://raj-aryan-portfolio-nine.vercel.app/)** · Reproduce the simulation locally using the instructions below; no public hosted demo is verified.


A complete AAT Part 2 Digital Communication lab project implementing binary Amplitude Shift Keying (ASK) with On-Off Keying (OOK), coherent detection, AWGN, and simulated BER analysis.

## Requirements

- Python 3.10 or later
- NumPy
- Matplotlib
- `python-docx` is only needed if regenerating the editable report

The project uses a deterministic random seed so the example plots and BER table are reproducible. No paid software or SciPy is required.

## Run the simulation

From this project folder, create and activate a virtual environment, install the listed packages, and run the program:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

`main.py` writes seven high-resolution PNG figures and `ber_results.csv` to `output/`. Re-running the program overwrites those generated results with the same seed and settings.

### Google Colab

Upload `main.py` and `requirements.txt` into the Colab session, then run:

```python
!pip install -r requirements.txt
!python main.py
```

The generated figures and CSV will appear in the session's `output/` folder.

## Project settings

- Sampling frequency: 40 kHz
- Carrier frequency: 2 kHz
- Bit duration: 10 ms (100 bit/s)
- Samples per bit: 400
- Carrier amplitude: 1 (peak)
- Modulation: binary OOK ASK, bit 1 transmits the carrier and bit 0 transmits zero
- Demo sequence: 16 bits at -4 dB Eb/N0
- BER sweep: 100,000 random bits at each Eb/N0 from −4 dB through 12 dB

## Files

- `main.py` — self-contained modulator, AWGN channel, coherent demodulator, BER sweep, and plot generation
- `requirements.txt` — packages needed to run the simulation
- `output/` — generated figures and measured BER CSV
- `report/` — editable DOCX and PDF technical report
- `presentation/` — editable PowerPoint deck

## Reproducibility and interpretation

The short waveform demonstration and the BER experiment are separate runs. BER values in the CSV and report are measured error counts divided by 100,000 bits for each SNR point. A zero count is reported as BER = 0; on a logarithmic plot it is shown at a labeled display floor and is never reported as a nonzero measurement. For small error counts, results naturally vary if the seed or bit count changes.

## Regression tests

Run `python -m unittest discover -s tests -v` from the repository root after installing dependencies. The tests check noiseless bit recovery and theoretical BER without running the full simulation or overwriting generated plots.
