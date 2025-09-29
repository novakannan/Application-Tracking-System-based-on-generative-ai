import fitz  # PyMuPDF
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import spacy

nlp = spacy.load("en_core_web_sm")  # Download model: python -m spacy download en_core_web_sm

def parse_pdf(file_path):
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def extract_keywords(text):
    doc = nlp(text)
    keywords = [ent.text for ent in doc.ents if ent.label_ in ["SKILL", "ORG", "GPE"]] + [token.text for token in doc if token.pos_ in ["NOUN", "PROPN"] and len(token.text) > 2]
    return list(set(keywords))  # Unique keywords

def generate_pdf(content, output_path):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    y = height - 50
    for line in content.split('\n'):
        c.drawString(50, y, line)
        y -= 15
        if y < 50:
            c.showPage()
            y = height - 50
    c.save()