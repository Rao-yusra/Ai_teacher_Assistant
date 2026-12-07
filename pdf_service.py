# pdf_service.py — FINAL FIXED VERSION
# textwrap hata diya hai, ab ye error nahi ayega

from fpdf import FPDF
from fpdf.enums import XPos, YPos

def _clean(text: str) -> str:
    if not text:
        return ""
    return (
        text.replace("—", "-")
        .replace("–", "-")
        .replace("“", '"').replace("”", '"')
        .replace("‘", "'").replace("’", "'")
        .replace("🎉", "").replace("✅", "")
        .encode("latin-1", "ignore").decode("latin-1")
    )

def _split_long_words(line: str, max_len: int = 70) -> str:
    # Agar koi aik lafz bohat lamba hai (jaise ________ ya link),
    # to usay chote tukron me tod do taake page se bahar na jaye
    words = []
    for word in line.split(" "):
        while len(word) > max_len:
            words.append(word[:max_len])
            word = word[max_len:]
        words.append(word)
    return " ".join(words)

def _make_pdf(title: str, lines: list[str]) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 18)
    pdf.multi_cell(
        w=0, h=10, text=_clean(title),
        new_x=XPos.LMARGIN, new_y=YPos.NEXT
    )
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 12)

    for raw_line in lines:
        line = _clean(raw_line)
        line = line.replace("#", "").replace("*", "").replace("_", "").strip()
        if line.startswith("="):
            continue
        if line == "":
            pdf.ln(4)
            continue

        line = _split_long_words(line)

        # Har line se pehle cursor ko left margin par wapis lao - YEHI ASAL FIX HAI
        pdf.set_x(pdf.l_margin)

        if line.startswith("Q") and ". " in line[:5]:
            pdf.set_font("Helvetica", "B", 12)
        elif line.startswith("Answer:"):
            pdf.set_font("Helvetica", "I", 12)
        else:
            pdf.set_font("Helvetica", "", 12)

        # fpdf khud line ko todega, hum textwrap nahi karenge
        pdf.multi_cell(
            w=0, h=8, text=line,
            new_x=XPos.LMARGIN, new_y=YPos.NEXT
        )

    return bytes(pdf.output())

def quiz_to_pdf(quiz, with_answers=True) -> bytes:
    from quiz_service import LETTERS, correct_option
    lines = []
    for number, q in enumerate(quiz.questions, start=1):
        lines.append(f"Q{number}. {q.question}")
        for letter, option in zip(LETTERS, q.options):
            lines.append(f"{letter}) {option}")
        if with_answers:
            lines.append(f"Answer: {q.answer} - {correct_option(q)} - {q.explanation}")
        lines.append("")
    return _make_pdf(quiz.title, lines)

def assignment_to_pdf(assignment_md: str) -> bytes:
    lines = assignment_md.split("\n")
    title = lines[0] if lines else "Assignment"
    return _make_pdf(title, lines[1:])