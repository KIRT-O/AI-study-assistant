import fitz


def extract_pdf_text(filepath):
    """Extract all text from a PDF file."""

    # Open the PDF file using PyMuPDF (fitz)
    doc = fitz.open(filepath)

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    return text


# function still under development, to split large text into smaller chunks for better processing by the Gemini API

#def split_text(text, chunk_size=8000):
    """ 
    Split large text into smaller chunks.
    """

#    chunks = []


#    for i in range(0, len(text), chunk_size):
#        chunks.append(text[i:i + chunk_size])

#    return chunks