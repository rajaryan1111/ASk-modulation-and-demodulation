"""Binary ASK / OOK modulation and coherent demodulation demonstration.

Run with: python main.py
All plots and the BER data table are written to output/.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt

# Reproducible simulation settings. An integer samples-per-bit ensures that
# every bit interval contains an exact integer number of carrier cycles.
RNG_SEED = 20261115
FS = 40_000                 # samples/second
FC = 2_000                  # carrier cycles/second
TB = 0.010                  # seconds/bit; FC*TB = 20 cycles/bit
SAMPLES_PER_BIT = int(FS * TB)
AMPLITUDE = 1.0              # carrier peak amplitude for a transmitted 1
DEMO_BITS = 16
DEMO_SNR_DB = -4.0  # Higher-noise live demonstration
BER_BITS = 100_000
SNR_DB_VALUES = np.array([-4, -2, 0, 2, 4, 6, 8, 10, 12], dtype=float)
OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def carrier_for_bits(n_bits: int) -> np.ndarray:
    """Return a cosine carrier spanning n_bits bit intervals."""
    t = np.arange(n_bits * SAMPLES_PER_BIT) / FS
    return np.cos(2.0 * np.pi * FC * t)


def modulate_ook(bits: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Map 1 to A*cos(2*pi*fc*t), and 0 to no carrier (OOK)."""
    carrier = carrier_for_bits(len(bits))
    envelope = np.repeat(bits.astype(float), SAMPLES_PER_BIT)
    return AMPLITUDE * envelope * carrier, carrier


def awgn_for_ebn0(signal: np.ndarray, ebn0_db: float, rng: np.random.Generator) -> np.ndarray:
    """Add real AWGN for the requested average bit-energy-to-N0 ratio.

    For equiprobable OOK bits, average Eb = A^2*Tb/4. A real sampled AWGN
    sequence has variance N0*FS/2. This makes the SNR axis Eb/N0 (dB).
    """
    eb = AMPLITUDE**2 * TB / 4.0
    n0 = eb / (10.0 ** (ebn0_db / 10.0))
    noise_std = np.sqrt(n0 * FS / 2.0)
    return signal + rng.normal(0.0, noise_std, size=signal.shape)


def coherent_demodulate(received: np.ndarray, n_bits: int) -> tuple[np.ndarray, np.ndarray, float]:
    """Multiply by synchronized carrier and integrate one bit at a time.

    The decision statistic is the inner product with the unit-amplitude
    carrier. With exact integer cycles, the noiseless '1' statistic is
    A*sum(cos^2); the OOK optimum threshold is halfway between 0 and that value.
    """
    local_carrier = carrier_for_bits(n_bits)
    product = received * local_carrier
    integrals = product.reshape(n_bits, SAMPLES_PER_BIT).sum(axis=1) / FS
    carrier_energy = (local_carrier[:SAMPLES_PER_BIT] ** 2).sum() / FS
    threshold = AMPLITUDE * carrier_energy / 2.0
    recovered = (integrals >= threshold).astype(np.uint8)
    return recovered, integrals, threshold


def theoretical_ook_ber(ebn0_db: np.ndarray) -> np.ndarray:
    """Coherent OOK BER for equiprobable bits: Q(sqrt(Eb/N0))."""
    x = 10.0 ** (np.asarray(ebn0_db, dtype=float) / 10.0)
    # Q(sqrt(x)) = 0.5*erfc(sqrt(x/2)); NumPy may not expose erfc on all builds,
    # so evaluate it with math.erfc element-by-element.
    import math
    return np.array([0.5 * math.erfc(np.sqrt(v / 2.0)) for v in x])


def save_waveform_figures(bits: np.ndarray, carrier: np.ndarray, tx: np.ndarray,
                          rx: np.ndarray, recovered: np.ndarray,
                          statistics: np.ndarray, threshold: float) -> None:
    """Save the requested labelled high-resolution waveform figures."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    n_show = len(bits)
    t_ms = np.arange(n_show * SAMPLES_PER_BIT) / FS * 1e3
    bit_edges_ms = np.arange(n_show + 1) * TB * 1e3
    view = slice(0, n_show * SAMPLES_PER_BIT)

    fig, ax = plt.subplots(figsize=(11, 2.8), constrained_layout=True)
    ax.step(bit_edges_ms[:-1], bits, where="post", color="#1769aa", linewidth=2, label="Input bits")
    ax.set(xlim=(0, bit_edges_ms[-1]), ylim=(-0.2, 1.2), yticks=[0, 1], xlabel="Time (ms)", ylabel="Bit value", title="Original Binary Input Sequence")
    ax.grid(True, alpha=.3); ax.legend(loc="upper right")
    fig.savefig(OUTPUT_DIR / "01_input_bits.png", dpi=220); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 2.8), constrained_layout=True)
    ax.plot(t_ms, carrier[view], color="#7451a6", linewidth=1.1, label=f"Carrier ({FC/1000:g} kHz)")
    ax.set(xlim=(0, 3*TB*1e3), xlabel="Time (ms)", ylabel="Amplitude", title="Sinusoidal Carrier (first three bit intervals)")
    ax.grid(True, alpha=.3); ax.legend(loc="upper right")
    fig.savefig(OUTPUT_DIR / "02_carrier.png", dpi=220); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 3.0), constrained_layout=True)
    ax.plot(t_ms, tx[view], color="#138a72", linewidth=1.0, label="OOK ASK signal")
    ax.step(bit_edges_ms[:-1], bits, where="post", color="#333333", alpha=.45, linewidth=1.3, label="Data envelope")
    ax.set(xlim=(0, bit_edges_ms[-1]), xlabel="Time (ms)", ylabel="Amplitude", title="Binary ASK Modulated Waveform")
    ax.grid(True, alpha=.3); ax.legend(loc="upper right")
    fig.savefig(OUTPUT_DIR / "03_ask_modulated.png", dpi=220); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 3.0), constrained_layout=True)
    ax.plot(t_ms, rx[view], color="#cc6b2c", linewidth=.85, label=f"Received signal at {DEMO_SNR_DB:g} dB Eb/N0")
    ax.set(xlim=(0, bit_edges_ms[-1]), xlabel="Time (ms)", ylabel="Amplitude", title="Noisy Received Signal")
    ax.grid(True, alpha=.3); ax.legend(loc="upper right")
    fig.savefig(OUTPUT_DIR / "04_noisy_received.png", dpi=220); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 2.8), constrained_layout=True)
    ax.step(bit_edges_ms[:-1], recovered, where="post", color="#bd3e3e", linewidth=2, label="Recovered bits")
    ax.set(xlim=(0, bit_edges_ms[-1]), ylim=(-.2, 1.2), yticks=[0, 1], xlabel="Time (ms)", ylabel="Bit value", title="Coherently Demodulated Binary Output")
    ax.grid(True, alpha=.3); ax.legend(loc="upper right")
    fig.savefig(OUTPUT_DIR / "05_recovered_bits.png", dpi=220); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 3.2), constrained_layout=True)
    idx = np.arange(n_show)
    ax.step(idx, bits, where="mid", color="#1769aa", linewidth=2, label="Transmitted")
    ax.plot(idx, recovered, "o", color="#d94841", markersize=5, label="Recovered")
    errors = np.flatnonzero(bits != recovered)
    if len(errors): ax.scatter(errors, recovered[errors], s=90, facecolors="none", edgecolors="black", label="Bit error")
    ax.set(xlim=(-.5, n_show-.5), ylim=(-.2, 1.2), yticks=[0, 1], xlabel="Bit index", ylabel="Bit value", title="Transmitted and Recovered Bit Comparison")
    ax.grid(True, alpha=.3); ax.legend(loc="upper right", ncol=3)
    fig.savefig(OUTPUT_DIR / "06_bit_comparison.png", dpi=220); plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(RNG_SEED)

    # One short sequence is used for readable waveform plots.
    demo_bits = rng.integers(0, 2, DEMO_BITS, dtype=np.uint8)
    tx_demo, carrier_demo = modulate_ook(demo_bits)
    rx_demo = awgn_for_ebn0(tx_demo, DEMO_SNR_DB, rng)
    recovered_demo, demo_stats, threshold = coherent_demodulate(rx_demo, DEMO_BITS)
    demo_ber = np.count_nonzero(demo_bits != recovered_demo) / DEMO_BITS
    save_waveform_figures(demo_bits, carrier_demo, tx_demo, rx_demo,
                          recovered_demo, demo_stats, threshold)

    # Independent large run per Eb/N0 point avoids reusing short plot data as
    # performance evidence. Counts and BER are saved exactly as measured.
    ber_rows = []
    for snr_db in SNR_DB_VALUES:
        bits = rng.integers(0, 2, BER_BITS, dtype=np.uint8)
        clean, _ = modulate_ook(bits)
        received = awgn_for_ebn0(clean, snr_db, rng)
        decided, _, _ = coherent_demodulate(received, BER_BITS)
        errors = int(np.count_nonzero(bits != decided))
        ber_rows.append((float(snr_db), BER_BITS, errors, errors / BER_BITS,
                         float(theoretical_ook_ber(np.array([snr_db]))[0])))
        print(f"Eb/N0={snr_db:>5.1f} dB: errors={errors:>5}/{BER_BITS}, BER={errors/BER_BITS:.6g}")

    with (OUTPUT_DIR / "ber_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["EbN0_dB", "bits", "errors", "simulated_BER", "theoretical_BER"])
        writer.writerows(ber_rows)

    fig, ax = plt.subplots(figsize=(8.8, 5.4), constrained_layout=True)
    x = np.array([r[0] for r in ber_rows]); measured = np.array([r[3] for r in ber_rows]); theory = np.array([r[4] for r in ber_rows])
    ax.semilogy(x, theory, color="#1769aa", linewidth=2, label="Theory: coherent OOK")
    nonzero = measured > 0
    ax.semilogy(x[nonzero], measured[nonzero], "o", color="#d94841", markersize=7, label=f"Simulation ({BER_BITS:,} bits/SNR)")
    zeros = ~nonzero
    if np.any(zeros):
        floor = 0.5 / BER_BITS
        ax.scatter(x[zeros], np.full(np.count_nonzero(zeros), floor), marker="v", color="#d94841", facecolors="none", label="0 errors (shown at plotting floor)")
        for sx in x[zeros]: ax.annotate("0 errors", (sx, floor), xytext=(3, 7), textcoords="offset points", fontsize=8)
    ax.set(xlabel="$E_b/N_0$ (dB)", ylabel="Bit error rate (BER)", title="Coherent OOK BER versus $E_b/N_0$", ylim=(1e-6, 1))
    ax.grid(True, which="both", alpha=.3); ax.legend(loc="lower left")
    fig.savefig(OUTPUT_DIR / "07_ber_vs_snr.png", dpi=240); plt.close(fig)

    print(f"Demo input:     {''.join(map(str, demo_bits.tolist()))}")
    print(f"Demo recovered:{''.join(map(str, recovered_demo.tolist()))}")
    print(f"Demo BER at {DEMO_SNR_DB:g} dB: {demo_ber:.6g} ({int(demo_ber*DEMO_BITS)}/{DEMO_BITS})")
    print(f"Threshold: {threshold:.6f}; samples/bit: {SAMPLES_PER_BIT}; output: {OUTPUT_DIR}")
    if not np.array_equal(demo_bits, recovered_demo):
        print("Note: this seeded short demonstration contains bit errors; use the BER run for statistics.")


if __name__ == "__main__":
    main()
