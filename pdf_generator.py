from fpdf import FPDF
from io import BytesIO

try:
    from docx import Document
except ImportError:
    Document = None

class QuestionPaperPDF(FPDF):
    def __init__(self, header_title="Generated Question Paper", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.header_title = header_title
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, self.header_title, 0, 1, 'C')
        self.ln(5)
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
    def chapter_title(self, title):
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(4)
def sanitize_text(text):
    replacements = {
        "–": "-", "“": '"', "”": '"', "’": "'", "‘": "'",
        "π": "pi", "∫": "integral ", "θ": "theta", "°": " deg",
        "×": "x", "÷": "/", "…": "...", "²": "^2", "³": "^3",
        "≤": "<=", "≥": ">=", "≠": "!=", "≈": "~", "±": "+/-",
        "∞": "infinity", "√": "sqrt", "α": "alpha", "β": "beta"
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode('latin-1', 'replace').decode('latin-1')
def create_pdf_bytes(data):
    pdf = QuestionPaperPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Topic: {data.get('title', 'Untitled')}", ln=True)
    if data.get('total_marks'):
        pdf.cell(0, 10, f"Total Marks: {data.get('total_marks')}", ln=True)
    pdf.ln(5)
    def print_questions(questions):
        for i, q in enumerate(questions, 1):
            marks = f"[{q.get('marks', '')} Marks]" if q.get('marks') else ""
            q_id = q.get('id')
            if not q_id:
                q_id = i
            q_text = f"{q_id}. {q.get('question', '')} {marks}"
            safe_q_text = sanitize_text(q_text)
            pdf.multi_cell(0, 10, safe_q_text)
            if q.get('options'):
                for opt in q['options']:
                    safe_opt = sanitize_text(f"   - {opt}")
                    pdf.cell(0, 8, safe_opt, ln=True)
            pdf.ln(2)
    pdf.chapter_title("Questions")
    if 'sections' in data:
        for section in data['sections']:
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, section.get('sectionName', 'Section'), ln=True)
            pdf.set_font('Arial', '', 12)
            qs = section.get('questions', []) + section.get('caseStudies', [])
            print_questions(qs)
            pdf.ln(3)
    else:
        print_questions(data.get('questions', []))
    pdf.add_page()
    pdf.chapter_title("Answer Key & Explanations")
    def print_answers(questions):
        for i, q in enumerate(questions, 1):
            q_id = q.get('id')
            if not q_id:
                q_id = i
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, f"Q{q_id} ({q.get('blooms_level', 'General')}):", ln=True)
            pdf.set_font("Arial", '', 12)
            safe_ans = sanitize_text(f"Answer: {q.get('answer', '')}\nExplanation: {q.get('explanation', 'N/A')}")
            pdf.multi_cell(0, 10, safe_ans)
            pdf.ln(2)
    if 'sections' in data:
        for section in data['sections']:
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, section.get('sectionName', 'Section'), ln=True)
            qs = section.get('questions', []) + section.get('caseStudies', [])
            print_answers(qs)
            pdf.ln(3)
    else:
        print_answers(data.get('questions', []))
    return pdf.output(dest='S').encode('latin-1')
def create_docx_bytes(data):
    if Document is None:
        raise ImportError("The 'python-docx' library is not installed. Please run: py -m pip install python-docx")
    doc = Document()
    doc.add_heading(data.get('title', 'Untitled'), 0)
    if data.get('total_marks'):
        doc.add_paragraph(f"Total Marks: {data.get('total_marks')}")
    def add_questions(questions):
        for i, q in enumerate(questions, 1):
            marks = f"[{q.get('marks', '')} Marks]" if q.get('marks') else ""
            q_id = q.get('id')
            if not q_id:
                q_id = i
            p = doc.add_paragraph()
            p.add_run(f"{q_id}. {q.get('question', '')} ").bold = True
            p.add_run(marks)
            if q.get('options'):
                for opt in q['options']:
                    doc.add_paragraph(opt, style='List Bullet')
    doc.add_heading("Questions", level=1)
    if 'sections' in data:
        for section in data['sections']:
            doc.add_heading(section.get('sectionName', 'Section'), level=2)
            qs = section.get('questions', []) + section.get('caseStudies', [])
            add_questions(qs)
    else:
        add_questions(data.get('questions', []))
    doc.add_page_break()
    doc.add_heading("Answer Key & Explanations", level=1)
    def add_answers(questions):
        for i, q in enumerate(questions, 1):
            q_id = q.get('id')
            if not q_id:
                q_id = i
            p = doc.add_paragraph()
            p.add_run(f"Q{q_id} ({q.get('blooms_level', 'General')}):").bold = True
            doc.add_paragraph(f"Answer: {q.get('answer', '')}")
            doc.add_paragraph(f"Explanation: {q.get('explanation', 'N/A')}")
    if 'sections' in data:
        for section in data['sections']:
            doc.add_heading(section.get('sectionName', 'Section'), level=2)
            qs = section.get('questions', []) + section.get('caseStudies', [])
            add_answers(qs)
    else:
        add_answers(data.get('questions', []))
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
def create_latex_bytes(data):
    latex = []
    latex.append(r"\documentclass{article}")
    latex.append(r"\usepackage{amsmath}")
    latex.append(r"\begin{document}")
    title = data.get('title', 'Untitled')
    latex.append(f"\\title{{{title}}}")
    latex.append(r"\date{}")
    latex.append(r"\maketitle")
    if data.get('total_marks'):
        latex.append(f"\\noindent \\textbf{{Total Marks:}} {data.get('total_marks')} \\\\")
    latex.append(r"\section*{Questions}")
    latex.append(r"\begin{enumerate}")
    def add_q_latex(questions):
        for q in questions:
            q_text = q.get('question', '').replace('%', '\\%').replace('$', '\\$')
            marks = f"[{q.get('marks')} Marks]" if q.get('marks') else ""
            latex.append(f"    \\item {q_text} \\textbf{{{marks}}}")
            if q.get('options'):
                latex.append(r"    \begin{itemize}")
                for opt in q['options']:
                    opt_text = opt.replace('%', '\\%').replace('$', '\\$')
                    latex.append(f"        \\item {opt_text}")
                latex.append(r"    \end{itemize}")
    if 'sections' in data:
        for section in data['sections']:
            latex.append(f"\\subsection*{{{section.get('sectionName', 'Section')}}}")
            qs = section.get('questions', []) + section.get('caseStudies', [])
            add_q_latex(qs)
    else:
        add_q_latex(data.get('questions', []))
    latex.append(r"\end{enumerate}")
    latex.append(r"\end{document}")
    return "\n".join(latex).encode('utf-8')