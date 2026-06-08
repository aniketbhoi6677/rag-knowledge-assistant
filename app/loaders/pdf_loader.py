# Import PdfReader from the pypdf library.
# PdfReader is used to open and read PDF files.
# It allows us to access all pages inside a PDF.
from pypdf import PdfReader


# Define a function named load_pdf.
# This function receives one input: file_path.
# file_path is the location of the PDF file.
# Example:
# "storage/documents/leave_policy.pdf"
# The type hint "str" means file_path should be a string.
def load_pdf(file_path: str):

    # Create a PdfReader object using the given PDF file path.
    # This opens the PDF file so we can read its pages.
    reader = PdfReader(file_path)

    # Create an empty string variable.
    # We will store all extracted PDF text inside this variable.
    text = ""

    # Loop through every page in the PDF.
    # reader.pages contains all pages of the PDF.
    # Each page is processed one by one.
    for page in reader.pages:

        # Extract text from the current page.
        # page.extract_text() gets readable text from that PDF page.
        # "\n" adds a new line after each page text.
        # += means append the new page text to the existing text.
        text += page.extract_text() + "\n"

    # Return the final extracted text.
    # This text can be used for chunking, embeddings, retrieval, and LLM context.
    return text