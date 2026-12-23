from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


OUT = Path(__file__).with_name("FinalProjectQC.pdf")


def build_pdf():
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="Resource Complexity Analysis of the Grover Search Algorithm",
        author="Showkath Ali Mohammed",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="TitleCustom",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        leading=21,
        spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#444444"),
        spaceAfter=14,
    ))
    styles.add(ParagraphStyle(
        name="SectionCustom",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        fontSize=13,
        leading=16,
        spaceBefore=8,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        spaceAfter=6,
    ))

    story = [
        Paragraph("Resource Complexity Analysis of the Grover Search Algorithm", styles["TitleCustom"]),
        Paragraph("Benchmarking Gate Count and Circuit Depth Scaling on Classical Simulators", styles["Subtitle"]),
        Paragraph("<b>Showkath Ali Mohammed</b><br/>Purdue University Northwest", styles["Subtitle"]),
        Paragraph("Abstract", styles["SectionCustom"]),
        Paragraph(
            "This report presents a scalable implementation and performance analysis of Grover's quantum "
            "search algorithm using Qiskit. The benchmark spans search spaces from N=16 (n=4 qubits) to "
            "N=1024 (n=10 qubits). It measures success probability, transpiled circuit depth, and total "
            "gate count after decomposition into a {u, cx} basis. The study quantifies hidden implementation "
            "overhead and explains why theoretical query complexity does not directly convert to physical "
            "advantage on NISQ hardware.",
            styles["BodyCustom"],
        ),
        Paragraph("I. Introduction", styles["SectionCustom"]),
        Paragraph(
            "Grover's algorithm reduces the logical query complexity of unstructured search from O(N) "
            "classically to O(sqrt(N)). In gate-based quantum computers, the oracle and diffusion operators "
            "must be synthesized from native gates. The practical cost depends on multi-controlled operation "
            "decomposition, circuit depth, and coherence-limited execution.",
            styles["BodyCustom"],
        ),
        Paragraph("II. Background and Methodology", styles["SectionCustom"]),
        Paragraph(
            "The algorithm consists of initialization by a tensor-product Hadamard transform, an oracle that "
            "marks the target state with a negative phase, and a diffuser that amplifies the marked amplitude. "
            "The phase oracle uses X gates to map arbitrary target bitstrings to the all-ones state, followed "
            "by a synthesized multi-controlled Z operation and uncomputation.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "The diffusion operator applies H, X, the same controlled-Z mechanism, X, and H. Qiskit circuits "
            "are transpiled with optimization level 3 to basis gates {u, cx}. Resource measurements count gates "
            "only after transpilation.",
            styles["BodyCustom"],
        ),
        PageBreak(),
        Paragraph("III. Implementation", styles["SectionCustom"]),
        Paragraph(
            "<b>Oracle.</b> The implementation validates a binary target matching the selected register size, "
            "maps '0' bits to '1' with X gates, synthesizes the phase flip, and restores the computational basis.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "<b>Diffuser.</b> H and X gates transform the reflection about |0> into the computational basis. "
            "An H-wrapped multi-controlled X applies the reflection, followed by X and H gates to restore the state.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "<b>Iteration count.</b> For search space N=2^n, the benchmark uses "
            "r = round((pi/4) sqrt(N)).",
            styles["BodyCustom"],
        ),
        Paragraph("IV. Experimental Results", styles["SectionCustom"]),
    ]

    data = [
        ["n", "N", "Iterations", "Success", "Depth", "Gates"],
        ["4", "16", "3", "96.03%", "158", "182"],
        ["6", "64", "6", "99.71%", "1,517", "2,053"],
        ["8", "256", "13", "98.59%", "6,504", "10,285"],
        ["10", "1,024", "25", "99.91%", "25,752", "35,520"],
    ]
    table = Table(data, repeatRows=1, colWidths=[0.55*inch]*6)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EEF3F8")]),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([
        table,
        Spacer(1, 10),
        Paragraph(
            "Success probabilities exceed 99% for n=6, n=8, and n=10. The 4-qubit case measured 96.03% "
            "because n=4 is only three ideal Grover iterations away from the theoretical optimum. Resource "
            "cost rises dramatically: from 182 transpiled gates at n=4 to 35,520 gates at n=10.",
            styles["BodyCustom"],
        ),
        Paragraph("V. Discussion", styles["SectionCustom"]),
        Paragraph(
            "Logical query complexity scales as sqrt(N), but physical gate count is affected by decomposing "
            "multi-controlled gates. The measured 10-qubit circuit reached depth 25,752 and is a severe "
            "bottleneck for NISQ execution. A logical speedup does not automatically become a physical "
            "speedup when native-gate decomposition and coherence constraints are included.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "The main limitation is hardware feasibility. The measured depth exceeds practical execution "
            "windows on near-term superconducting processors, where noise and decoherence can dominate "
            "the result before all iterations finish.",
            styles["BodyCustom"],
        ),
        Paragraph("VI. Conclusion", styles["SectionCustom"]),
        Paragraph(
            "Grover search was implemented and benchmarked for 4, 6, 8, and 10 qubits. Logical correctness "
            "is strong, but transpilation exposes substantial hidden resource overhead. Circuit depth and "
            "gate count grow prohibitively for near-term hardware, making fault-tolerant implementations "
            "or alternative fixed-depth approaches necessary for larger searches.",
            styles["BodyCustom"],
        ),
        Paragraph("VII. AI Disclosure", styles["SectionCustom"]),
        Paragraph(
            "Generative AI tools were used for language refinement and structural organization. Technical "
            "content, algorithms, measured results, and interpretations were independently created and "
            "verified by the author.",
            styles["BodyCustom"],
        ),
        Paragraph("References", styles["SectionCustom"]),
        Paragraph(
            "[1] L. K. Grover, \"A fast quantum mechanical algorithm for database search,\" STOC, 1996.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "[2] M. A. Nielsen and I. L. Chuang, Quantum Computation and Quantum Information, 2010.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "[3] A. Barenco et al., \"Elementary gates for quantum computation,\" Physical Review A, 1995.",
            styles["BodyCustom"],
        ),
        Paragraph(
            "[4] Qiskit Community, \"Qiskit: An Open-source Framework for Quantum Computing,\" 2024.",
            styles["BodyCustom"],
        ),
    ])

    doc.build(story)


if __name__ == "__main__":
    build_pdf()
    print(OUT)
