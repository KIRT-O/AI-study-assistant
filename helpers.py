import fitz
import sqlite3
import os
from werkzeug.utils import secure_filename
from flask import redirect

from flask import current_app


def check_database_exists(db):
    # Check if the SQLite database file exists.
    if os.path.isfile(db):
        return True
    else:
        return False


def create_database(db):
    # Create the SQLite database and the users table.

    # if the database file does not exist, create it 
    conn = sqlite3.connect(db)

    # create a cursor object to execute SQL commands
    cursor = conn.cursor()
    
    # Create the users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')

    # save (commit) the changes
    conn.commit()

    # close the connection
    conn.close()


def extract_pdf_text(filepath):
    # Extract all text from a PDF file.

    # Open the PDF file using PyMuPDF (fitz)
    doc = fitz.open(filepath)

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    return text


def handle_pdf(path, pdfFile, generation):

    # Check if the user submitted an empty form without selecting a file
    if pdfFile.filename == "":
        return redirect(path)

    # Security check: Ensure the file extension is strictly '.pdf'
    if not pdfFile.filename.lower().endswith(".pdf"):
        return "Only PDF files are allowed." 

    # Clean the filename to prevent directory traversal attacks
    filename = secure_filename(pdfFile.filename)

    # Save the file to the designated uploads folder
    filepath = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        filename
    )
    pdfFile.save(filepath)
    
    try:
        # Extract text from the uploaded PDF using the helper function
        text = extract_pdf_text(filepath)

        # make our gemini API summarize the extracted text
        result = generation(text)
        return result
    
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)  # remove the uploaded PDF file after processing to save space
    


# function still under development, to split large text into smaller chunks for better processing by the Gemini API

#def split_text(text, chunk_size=8000):
    # Split large text into smaller chunks.
    

#    chunks = []


#    for i in range(0, len(text), chunk_size):
#        chunks.append(text[i:i + chunk_size])

#    return chunks