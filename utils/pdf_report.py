from fpdf import FPDF
from datetime import datetime
import tempfile
import os
import requests


def ensure_font_exists():
    """
    Downloads a verified Unicode font (NotoSans-Regular.ttf) from Google Fonts.
    Automatically saves it in /fonts/ if missing.
    """
    fonts_dir = os.path.join(os.path.dirname(__file__), "../fonts")
    os.makedirs(fonts_dir, exist_ok=True)
    font_path = os.path.join(fonts_dir, "NotoSans-Regular.ttf")

    if not os.path.exists(font_path):
        print("📥 Downloading NotoSans-Regular.ttf (Unicode font for PDFs)...")
        url = "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/NotoSans/NotoSans-Regular.ttf"
        r = requests.get(url, allow_redirects=True)
        if r.status_code == 200:
            with open(font_path, "wb") as f:
                f.write(r.content)
        else:
            raise RuntimeError("Failed to download NotoSans-Regular.ttf. Please check your connection.")
    return font_path


class PDFReport(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
        font_path = ensure_font_exists()

        self.add_font("NotoSans", "", font_path, uni=True)
        self.add_font("NotoSans", "B", font_path, uni=True)
        self.set_font("NotoSans", "", 12)

    # -------------------------------------------------
    # HEADER
    # -------------------------------------------------
    def header(self):
        self.set_font("NotoSans", "B", 16)
        self.cell(0, 10, "📊 InsightIQ — AI Data Insights Report", ln=True, align="C")
        self.ln(5)
        self.set_font("NotoSans", "", 10)
        self.cell(0, 8, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        self.ln(5)

    # -------------------------------------------------
    # FOOTER
    # -------------------------------------------------
    def footer(self):
        self.set_y(-15)
        self.set_font("NotoSans", "", 9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")


# -------------------------------------------------
# REPORT GENERATOR FUNCTION
# -------------------------------------------------
def generate_pdf_report(df, ai_summary, chart_files):
    """
    Generates a professional, Unicode-safe PDF report for InsightIQ
    """
    pdf = PDFReport()
    pdf.add_page()

    # 🧠 Executive Summary
    pdf.set_font("NotoSans", "B", 14)
    pdf.cell(0, 10, "🧠 Executive AI Summary", ln=True)
    pdf.set_font("NotoSans", "", 12)
    pdf.multi_cell(0, 8, ai_summary)
    pdf.ln(8)

    # 📂 Dataset Overview
    pdf.set_font("NotoSans", "B", 14)
    pdf.cell(0, 10, "📂 Dataset Overview", ln=True)
    pdf.set_font("NotoSans", "", 12)
    pdf.cell(0, 8, f"Rows: {df.shape[0]} | Columns: {df.shape[1]}", ln=True)
    pdf.multi_cell(0, 8, f"Columns: {', '.join(df.columns)}")
    pdf.ln(8)

    # 📈 Visual Analytics
    if chart_files:
        pdf.set_font("NotoSans", "B", 14)
        pdf.cell(0, 10, "📈 Visual Analytics", ln=True)
        pdf.ln(5)
        for chart in chart_files:
            try:
                pdf.image(chart, x=15, w=170)
                pdf.ln(10)
            except Exception as e:
                pdf.set_font("NotoSans", "", 10)
                pdf.multi_cell(0, 6, f"⚠️ Could not load chart {chart}: {e}")

    # Save the PDF
    tmp_dir = tempfile.gettempdir()
    file_path = os.path.join(tmp_dir, f"InsightIQ_Report_{datetime.now().strftime('%H%M%S')}.pdf")
    pdf.output(file_path)
    return file_path
