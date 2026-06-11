import pdfplumber
import docx
# import os


def read_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text


def read_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

#
# def extract_text(file_path):
#     if file_path.endswith(".pdf"):
#         return read_pdf(file_path)
#     elif file_path.endswith(".docx"):
#         return read_docx(file_path)
#     else:
#         return ""


def extract_text(file_path):
    text = ""

    if file_path.lower().endswith(".pdf"):
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""

    elif file_path.lower().endswith(".docx"):
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"

    # print("RAW TEXT PREVIEW:\n", text[:500])
    # print("LOWER TEXT:\n", text.lower()[:500])
    # print("HAS HYDERABAD?", "hyderabad" in text.lower())

    return text