"""Build the editable ASK/OOK technical report from actual project outputs."""
from pathlib import Path
import csv
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "ASK_OOK_Technical_Report.docx"
IMG = ROOT / "output"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tc_pr.append(shd)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers)); table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Light Shading Accent 1"
    for c, h in zip(table.rows[0].cells, headers):
        c.text = str(h); set_cell_shading(c, "17365D")
        for run in c.paragraphs[0].runs:
            run.bold = True; run.font.color.rgb = RGBColor(255,255,255); run.font.size = Pt(9)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = str(value); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                for run in p.runs: run.font.size = Pt(9)
    if widths:
        for row in table.rows:
            tr_pr = row._tr.get_or_add_trPr()
            cant_split = OxmlElement("w:cantSplit")
            tr_pr.append(cant_split)
            for cell, width in zip(row.cells, widths): cell.width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def figure(doc, file, caption, width=6.35):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(IMG / file), width=Inches(width))
    cap = doc.add_paragraph(caption); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in cap.runs: r.italic = True; r.font.size = Pt(9); r.font.color.rgb = RGBColor(70,80,92)


def main():
    rows=list(csv.DictReader((IMG/"ber_results.csv").open(encoding="utf-8")))

    doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.72); sec.bottom_margin=Inches(.7); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
    sec.different_first_page_header_footer = True
    styles=doc.styles; styles["Normal"].font.name="Aptos"; styles["Normal"].font.size=Pt(10.5)
    styles["Normal"].paragraph_format.space_after=Pt(6)
    for name in ("Heading 1","Heading 2","Heading 3"):
        styles[name].font.name="Aptos Display"; styles[name].font.color.rgb=RGBColor(0,0,0)
    styles["Heading 1"].font.size=Pt(16); styles["Heading 1"].font.bold=True
    styles["Heading 2"].font.size=Pt(12); styles["Heading 2"].font.bold=True

    # Template-matched header and footer, hidden on the cover page.
    header=sec.header.paragraphs[0]; header.paragraph_format.space_after=Pt(3)
    header.paragraph_format.tab_stops.add_tab_stop(Inches(6.85), WD_TAB_ALIGNMENT.RIGHT)
    r=header.add_run("ASK Modulation and Demodulation Using Python"); r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor(40,50,60)
    r=header.add_run("\t2025-2026"); r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor(23,54,93)
    pPr=header._p.get_or_add_pPr(); pBdr=OxmlElement("w:pBdr"); bottom=OxmlElement("w:bottom"); bottom.set(qn("w:val"),"single"); bottom.set(qn("w:sz"),"8"); bottom.set(qn("w:space"),"4"); bottom.set(qn("w:color"),"808080"); pBdr.append(bottom); pPr.append(pBdr)
    footer=sec.footer.paragraphs[0]; footer.paragraph_format.tab_stops.add_tab_stop(Inches(6.85), WD_TAB_ALIGNMENT.RIGHT)
    r=footer.add_run("Department of Electronics and Telecommunication Engineering, DSCE, Bangalore"); r.font.size=Pt(8); r.bold=True; r.font.color.rgb=RGBColor(70,70,70)
    r=footer.add_run("\tPage "); r.font.size=Pt(8); r.bold=True
    fld=OxmlElement("w:fldSimple"); fld.set(qn("w:instr"),"PAGE"); footer._p.append(fld)

    # Cover page follows the supplied DSCE / VTU assignment-report template.
    sec.top_margin=Inches(.38); sec.bottom_margin=Inches(.38); sec.left_margin=Inches(.55); sec.right_margin=Inches(.55)
    cover=doc.add_table(rows=1, cols=2); cover.alignment=WD_TABLE_ALIGNMENT.CENTER; cover.autofit=False
    cover.columns[0].width=Inches(1.25); cover.columns[1].width=Inches(6.0)
    cell=cover.cell(0,0); cell.width=Inches(1.25); cell.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
    cell.paragraphs[0].add_run().add_picture(str(IMG/"dsce_logo.png"),width=Inches(1.05))
    cell=cover.cell(0,1); cell.width=Inches(6.0); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p=cell.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run("DAYANANDA SAGAR COLLEGE OF ENGINEERING"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=RGBColor(0,145,210)
    p=cell.add_paragraph("Shavige Malleshwara Hills, Kumaraswamy Layout, Bangalore-560078"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.size=Pt(8.5)
    p=cell.add_paragraph("(An Autonomous Institute affiliated to VTU, Accredited by NAAC with ‘A’ Grade, UGC & ISO Certified)"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.size=Pt(8)
    for row in cover.rows:
        for c in row.cells:
            borders=OxmlElement("w:tcBorders")
            for edge in ("top","left","bottom","right","insideH","insideV"):
                e=OxmlElement(f"w:{edge}"); e.set(qn("w:val"),"nil"); borders.append(e)
            c._tc.get_or_add_tcPr().append(borders)
    p=doc.add_paragraph("VISVESVARAYA TECHNOLOGICAL UNIVERSITY"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(2); p.paragraph_format.space_after=Pt(0)
    for r in p.runs: r.bold=True; r.font.size=Pt(12); r.font.color.rgb=RGBColor(160,55,48)
    p=doc.add_paragraph("‘JnanaSangama’, Belagavi-18, Karnataka, India."); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0)
    for r in p.runs: r.font.size=Pt(9)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0); p.add_run().add_picture(str(IMG/"vtu_logo.png"),width=Inches(.8))
    p=doc.add_paragraph("Department of Electronics and Telecommunication Engineering"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0)
    for r in p.runs: r.bold=True; r.font.size=Pt(13); r.font.color.rgb=RGBColor(160,55,48)
    p=doc.add_paragraph("Accredited by National Board of Accreditation (NBA)"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0)
    for r in p.runs: r.bold=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor(23,54,93)
    p=doc.add_paragraph("2025-26"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(4)
    for r in p.runs: r.font.size=Pt(11)
    p=doc.add_paragraph("BE V Sem     Sec B"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(1)
    for r in p.runs: r.bold=True; r.font.size=Pt(13)
    p=doc.add_paragraph("Title: ASK Modulation and Demodulation Using Python"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(1)
    for r in p.runs: r.bold=True; r.font.size=Pt(13)
    p=doc.add_paragraph("Course Code: Digital Communications 22ET51"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(3)
    for r in p.runs: r.bold=True; r.font.size=Pt(12)
    p=doc.add_paragraph("ASSIGNMENT REPORT"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(5)
    for r in p.runs: r.bold=True; r.font.size=Pt(14)
    student_table=doc.add_table(rows=1,cols=4); student_table.alignment=WD_TABLE_ALIGNMENT.CENTER; student_table.style="Table Grid"
    for c,t in zip(student_table.rows[0].cells,["S. No.","Student Name","USN","Marks"]):
        c.text=t; c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
        for r in c.paragraphs[0].runs: r.bold=True; r.font.size=Pt(10)
    for i,(name,usn) in enumerate([("Raj Aryan","1DS24ET080"),("Tushita Modi","1DS24ET116")],1):
        cells=student_table.add_row().cells
        for c,t in zip(cells,[str(i),name,usn,""]):
            c.text=t; c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
            for r in c.paragraphs[0].runs: r.font.size=Pt(9.5)
    sig=doc.add_table(rows=1,cols=2); sig.alignment=WD_TABLE_ALIGNMENT.CENTER; sig.autofit=False
    sig.columns[0].width=Inches(3.65); sig.columns[1].width=Inches(3.65)
    for c,text,align in [(sig.cell(0,0),"Course Co-Ordinator",WD_ALIGN_PARAGRAPH.LEFT),(sig.cell(0,1),"HOD, ETE",WD_ALIGN_PARAGRAPH.RIGHT)]:
        c.text=text; c.paragraphs[0].alignment=align
        for r in c.paragraphs[0].runs: r.bold=True; r.font.size=Pt(10)
        borders=OxmlElement("w:tcBorders")
        for edge in ("top","left","bottom","right","insideH","insideV"):
            e=OxmlElement(f"w:{edge}"); e.set(qn("w:val"),"nil"); borders.append(e)
        c._tc.get_or_add_tcPr().append(borders)
    doc.add_page_break()

    # Assignment overview page follows the template's requested summary fields.
    p=doc.add_heading("Assignment Overview",level=1); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_table(doc,["Template item","Project details"],[
        ["Title of Presentation / Demo","ASK Modulation and Demodulation Using Python"],
        ["Class and Section","BE V Semester; Section B"],
        ["Team Members and USN","Raj Aryan — 1DS24ET080\nTushita Modi — 1DS24ET116"],
        ["Code / Diagram and Modules","Bit source and carrier generator; OOK amplitude gate; AWGN channel; coherent multiply-and-integrate receiver; threshold decision and BER analysis. See Figures 4.1–4.2."],
        ["Results / Graphs","The 16-bit demo recovers all bits at 12 dB Eb/N0. In separate 100,000-bit BER runs, BER decreases from 0.26426 at −4 dB to 0.00005 at 12 dB. See Figures 9.1–9.6 and 10.1."],
        ["Open-source Tools and References","Python 3, NumPy and Matplotlib; communications references are listed at the end of the report."]
    ],[1.65,4.65])
    doc.add_page_break()
    p=doc.add_heading("LIST OF FIGURES",level=1); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_table(doc,["Title","Page No."],[["Fig 4.1: Binary OOK ASK modulator","6"],["Fig 4.2: Coherent OOK ASK demodulator","6"],["Fig 9.1: Original binary input sequence","8"],["Fig 9.2: Sinusoidal carrier","8"],["Fig 9.3: Binary ASK modulated waveform","9"],["Fig 9.4: Noisy received signal","9"],["Fig 9.5: Recovered binary output","9"],["Fig 9.6: Transmitted and recovered bit comparison","9"],["Fig 10.1: BER versus Eb/N0","10"]],[5.45,.85])
    doc.add_page_break()
    p=doc.add_heading("LIST OF TABLES",level=1); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_table(doc,["Title","Page No."],[["Table 6.1: Software and hardware requirements","7"],["Table 8.1: Simulation parameters","8"],["Table 10.1: BER results","10"]],[5.45,.85])
    doc.add_page_break()

    doc.add_heading("Abstract", level=1)
    doc.add_paragraph("This assignment implements a complete binary Amplitude Shift Keying (ASK) communication link using On-Off Keying (OOK). A random bit stream controls the presence or absence of a sinusoidal carrier. The transmitted waveform passes through an additive white Gaussian noise (AWGN) channel, after which a synchronized coherent receiver multiplies the received samples by a local carrier, integrates over each bit period, and compares the result with a decision threshold. The Python program generates labelled waveform plots and estimates bit error rate (BER) at nine Eb/N0 values using 100,000 bits per point. The seeded 16-bit demonstration at 12 dB recovers all 16 bits. In the separate BER experiment, measured BER falls from 0.26426 at −4 dB to 0.00005 at 12 dB, in agreement with the expected improvement as noise becomes weaker relative to signal energy.")
    doc.add_heading("1. Introduction", level=1)
    doc.add_paragraph("Digital modulation maps discrete information symbols onto parameters of a continuous-time carrier. In ASK, the carrier amplitude is selected according to the data symbol while carrier frequency and phase remain fixed. OOK is the simplest binary ASK form: a carrier is sent for binary 1 and no carrier is sent for binary 0. Its simple transmitter makes it useful for learning digital link design, though its amplitude-based detection is sensitive to noise, attenuation and interference.")
    doc.add_paragraph("This project models the complete baseband-to-passband bit link and evaluates its performance in AWGN. It is a numerical simulation; no physical transmitter, receiver or laboratory measurement is claimed.")
    doc.add_heading("2. Objectives", level=1)
    for item in ["Generate a reproducible random binary sequence and sinusoidal carrier.","Implement binary OOK ASK and coherent integration detection.","Add AWGN using an Eb/N0-based noise model.","Plot input, carrier, transmitted, received, recovered and compared waveforms.","Measure BER over a range of Eb/N0 values and compare against theory.","Explain the code, assumptions, results, limitations and applications."]:
        doc.add_paragraph(item, style="List Bullet")
    doc.add_heading("3. Digital Modulation and ASK Theory", level=1)
    doc.add_paragraph("A carrier is a sinusoid used to represent information in a frequency band suitable for transmission. Modulation changes a carrier parameter in response to a message. Binary ASK uses one of two amplitudes for the two possible bits. For OOK the amplitudes are A0 = 0 and A1 = A, so the binary envelope directly gates the carrier.")
    doc.add_heading("3.1 Mathematical representation", level=2)
    doc.add_paragraph("For bit interval k, 0 ≤ t < Tb, the OOK waveform is s_k(t) = A_k cos(2π f_c t), where A_k = A b_k and b_k ∈ {0,1}. Thus s_0(t) = 0 and s_1(t) = A cos(2π f_c t). In the simulation the carrier phase is zero and remains synchronized at the receiver.")
    doc.add_paragraph("The energy of a transmitted 1 is E1 = ∫₀ᵀᵇ A² cos²(2πfct) dt = A²Tb/2 when Tb contains an integer number of carrier half-cycles. With equiprobable bits, the average energy per bit is Eb = E1/2 = A²Tb/4. The 0 symbol has zero signal energy.")
    doc.add_paragraph("The received signal is r(t) = s(t) + n(t), where n(t) is zero-mean AWGN with two-sided power spectral density N0/2. The coherent receiver computes z_k = ∫ₖᵀᵇ⁽ᵏ⁺¹⁾ r(t) cos(2πfct) dt. For a synchronized carrier and the chosen OOK symbols, the optimum equal-prior threshold is γ = A Tb/4. Decide 1 when z_k ≥ γ; otherwise decide 0.")
    doc.add_paragraph("For coherent OOK with equiprobable symbols in AWGN, theoretical BER is P_b = Q(√(Eb/N0)) = ½ erfc(√(Eb/(2N0))). The horizontal axis in this experiment is Eb/N0 in dB: 10 log₁₀(Eb/N0).")
    doc.add_heading("4. Modulator and Demodulator Block Diagrams", level=1)
    figure(doc,"08_modulator_block_diagram.png","Fig 4.1: Binary OOK ASK modulator. The binary data gates the carrier.")
    figure(doc,"09_demodulator_block_diagram.png","Fig 4.2: Coherent OOK ASK demodulator with bit decision threshold.")
    doc.add_heading("5. Methodology", level=1)
    for item in ["Set Fs = 40 kHz, fc = 2 kHz, Tb = 10 ms and A = 1. Since Fs·Tb = 400 samples/bit and fc·Tb = 20 carrier cycles/bit, sampling is 20 times the carrier frequency and each bit spans an integer number of cycles.","Generate independent random bits with NumPy's seeded generator. Repeat each bit for 400 samples and multiply by the sampled cosine carrier. This yields carrier bursts for ones and zero-amplitude intervals for zeros.","Compute average OOK bit energy Eb = A²Tb/4. For requested Eb/N0, derive N0 = Eb/(Eb/N0), then add real Gaussian noise with variance N0Fs/2 to each sample.","At the receiver, multiply by the same phase-aligned carrier, sum/integrate the 400 samples in each bit period, and compare against the half-energy threshold.","For BER, repeat the channel and receiver for nine Eb/N0 values, each with a fresh 100,000-bit sequence. Count mismatches and divide by 100,000. Plot simulated values alongside theoretical coherent OOK BER."]:
        doc.add_paragraph(item, style="List Number")
    doc.add_page_break()
    doc.add_heading("6. Software and Hardware Requirements", level=1)
    doc.add_paragraph("Table 6.1: Software and hardware requirements").runs[0].bold=True
    add_table(doc,["Category","Requirement"],[["Software","Python 3.10+; NumPy; Matplotlib; optional python-docx for report rebuilding"],["Operating systems","Windows, macOS, Linux, or Google Colab"],["Hardware","Ordinary laptop/desktop; no special communication hardware required"],["Network / license","No network connection or paid software required after dependencies are installed"]],[1.5,4.8])
    doc.add_heading("7. Implementation and Code Explanation", level=1)
    doc.add_paragraph("The executable source is main.py. It is self-contained apart from NumPy and Matplotlib and is divided into small functions: carrier_for_bits creates the synchronized reference, modulate_ook gates that carrier with the repeated bit envelope, awgn_for_ebn0 applies the noise model, and coherent_demodulate performs the integrate-and-dump decision. The main routine creates readable demo figures and runs an independent long BER experiment.")
    doc.add_paragraph("The demodulator uses vectorized NumPy operations. After multiplying received samples by the local carrier, reshape(n_bits, samples_per_bit) groups the samples belonging to each bit. Summing each row and dividing by Fs approximates the continuous-time integral. The threshold is half the noiseless 1-symbol correlator output. Since the reference carrier is synchronized, no carrier recovery loop is required in this model.")
    doc.add_paragraph("Noise variance is set from Eb/N0 rather than from a manually selected waveform SNR. For real sampled white noise, variance is N0Fs/2; the simulation uses the average OOK bit energy A²Tb/4. This convention makes simulated and theoretical BER directly comparable.")
    doc.add_heading("7.1 Core Python Functions", level=2)
    doc.add_paragraph("The following excerpt shows the OOK signal generation and coherent integrate-and-dump decision. The complete, commented program, including plotting and the BER sweep, is supplied as main.py.")
    code = '''def modulate_ook(bits):
    carrier = carrier_for_bits(len(bits))
    envelope = np.repeat(bits.astype(float), SAMPLES_PER_BIT)
    return AMPLITUDE * envelope * carrier, carrier

def coherent_demodulate(received, n_bits):
    local_carrier = carrier_for_bits(n_bits)
    product = received * local_carrier
    integrals = product.reshape(n_bits, SAMPLES_PER_BIT).sum(axis=1) / FS
    carrier_energy = (local_carrier[:SAMPLES_PER_BIT] ** 2).sum() / FS
    threshold = AMPLITUDE * carrier_energy / 2.0
    recovered = (integrals >= threshold).astype(np.uint8)
    return recovered, integrals, threshold'''
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.left_indent = Inches(.25)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(code); run.font.name = "Courier New"; run.font.size = Pt(8.5); run.font.color.rgb = RGBColor(25,45,65)
    doc.add_page_break()
    doc.add_heading("8. Simulation Parameters", level=1)
    doc.add_paragraph("Table 8.1: Simulation parameters").runs[0].bold=True
    add_table(doc,["Parameter","Value","Purpose"],[["Sampling frequency Fs","40,000 samples/s","20× carrier frequency"],["Carrier frequency fc","2,000 Hz","Sinusoidal carrier"],["Bit duration Tb","0.010 s","Bit rate 100 bit/s"],["Samples per bit","400","Fs × Tb"],["Carrier peak amplitude A","1.0","OOK 1-symbol amplitude"],["Demo stream","16 bits; 12 dB Eb/N0","Waveform figures and bit comparison"],["BER sequence","100,000 bits per point","Statistical performance estimate"],["Eb/N0 points","−4, −2, 0, 2, 4, 6, 8, 10, 12 dB","BER sweep"],["Random seed","20261115","Reproducibility"]],[1.35,1.7,3.25])
    doc.add_heading("9. Simulation Results", level=1)
    doc.add_paragraph("Figures 9.1–9.6 are generated by main.py from the seeded demonstration sequence and its noisy received samples. The first 16 input bits are 0010010101101000. At 12 dB Eb/N0 the recovered sequence is identical, giving 0 errors in this short example. This is an observed result for this seed and short sequence, not a guarantee that every noisy packet has zero errors.")
    figure(doc,"01_input_bits.png","Fig 9.1: Original binary input sequence.")
    figure(doc,"02_carrier.png","Fig 9.2: Sinusoidal carrier over the first three bit intervals.")
    figure(doc,"03_ask_modulated.png","Fig 9.3: OOK ASK carrier bursts controlled by the binary envelope.")
    figure(doc,"04_noisy_received.png","Fig 9.4: AWGN-corrupted received waveform at 12 dB Eb/N0.")
    figure(doc,"05_recovered_bits.png","Fig 9.5: Recovered bits after coherent integration and thresholding.")
    figure(doc,"06_bit_comparison.png","Fig 9.6: Transmitted and recovered bit decisions for the demo.")
    doc.add_heading("10. BER Analysis", level=1)
    doc.add_paragraph("The BER experiment uses nine independent random sequences of 100,000 bits. Table 10.1 reports measured error counts and BER values from output/ber_results.csv. BER decreases as Eb/N0 increases because the receiver's decision statistic becomes less likely to cross the threshold incorrectly when noise variance is smaller relative to signal energy. At high Eb/N0, a finite simulation may observe very few errors or none; a zero count means the observed BER is zero for that finite run and does not imply the true probability is zero.")
    doc.add_paragraph("Table 10.1: BER results from the simulation").runs[0].bold=True
    add_table(doc,["Eb/N0 (dB)","Bits","Errors","Measured BER","Theory BER"],[[f"{float(r['EbN0_dB']):g}",f"{int(r['bits']):,}",f"{int(r['errors']):,}",f"{float(r['simulated_BER']):.5g}",f"{float(r['theoretical_BER']):.5g}"] for r in rows],[1.0,1.0,1.0,1.35,1.35])
    figure(doc,"07_ber_vs_snr.png","Fig 10.1: Measured BER and theoretical coherent OOK curve. Zero-error samples, if present, use a labeled plotting floor.",width=5.9)
    doc.add_paragraph("Figure 10.1 compares the simulated BER with the theoretical coherent OOK result. The vertical axis is logarithmic, so each major division represents a tenfold change in BER. Both curves fall as Eb/N0 increases, showing that a stronger signal relative to the noise produces fewer detection errors. The measured points closely follow theory; small differences are expected because each point uses a finite Monte Carlo run of 100,000 bits. At 12 dB, 5 errors give a measured BER of 5×10⁻⁵. A longer run would improve the statistical resolution at high Eb/N0, at the cost of longer execution time.")
    doc.add_heading("11. Advantages, Disadvantages and Applications", level=1)
    doc.add_heading("Advantages", level=2)
    for t in ["Simple transmitter: the binary signal switches a carrier on and off.","Easy to visualize and explain in a laboratory simulation.","Can be implemented with a modest circuit when requirements are simple."]:
        doc.add_paragraph(t, style="List Bullet")
    doc.add_heading("Disadvantages", level=2)
    for t in ["Amplitude noise, fading and gain changes directly affect symbol decisions.","Coherent detection needs carrier frequency and phase synchronization.","OOK uses a zero-energy symbol and is less power efficient than some constant-envelope alternatives for comparable constraints."]:
        doc.add_paragraph(t, style="List Bullet")
    doc.add_heading("Applications", level=2)
    doc.add_paragraph("OOK and related amplitude-keyed signaling appear in simple optical links, infrared remote control, low-cost short-range radio, optical identification and introductory communication demonstrations. The suitability of any specific implementation depends on its channel, regulation, range and reliability requirements.")
    doc.add_heading("12. Limitations", level=1)
    doc.add_paragraph("This idealized simulation assumes perfect bit timing, a known carrier frequency and phase, an AWGN-only channel, equal prior probability for 0 and 1, and no filtering, oscillator offset, fading, pulse shaping or quantization. Hardware measurements would include additional impairments. The BER plot is based on finite Monte Carlo counts, so its high-SNR tail has limited statistical resolution.")
    doc.add_heading("13. Conclusion", level=1)
    doc.add_paragraph("The project successfully implements binary OOK ASK generation, transmission through AWGN and coherent integrate-and-dump demodulation in Python. With Fs = 40 kHz and fc = 2 kHz, the carrier is adequately sampled and the exact integer-cycle bit interval simplifies the receiver threshold. The generated waveform figures show the modulation and decision process. The BER experiment demonstrates the expected reduction in errors as Eb/N0 increases and agrees with the coherent OOK theoretical trend. The result provides a reproducible foundation for later study of noncoherent detection, fading channels and timing or carrier synchronization.")
    doc.add_heading("References", level=1)
    refs=["S. Haykin, Communication Systems, 5th ed., John Wiley & Sons, 2009.","J. G. Proakis and M. Salehi, Digital Communications, 5th ed., McGraw-Hill, 2008.","B. Sklar, Digital Communications: Fundamentals and Applications, 2nd ed., Prentice Hall, 2001.","M. K. Simon, S. M. Hinedi and W. C. Lindsey, Digital Communication Techniques: Signal Design and Detection, Prentice Hall, 1995.","NumPy Developers, NumPy documentation, https://numpy.org/doc/ .","Matplotlib Development Team, Matplotlib documentation, https://matplotlib.org/stable/ ."]
    for i, ref in enumerate(refs, 1): doc.add_paragraph(f"{i}. {ref}")
    doc.save(OUT); print(OUT)

if __name__=="__main__": main()
