import io
import docx
import fitz  # PyMuPDF
import streamlit as st

# NEW: Import the Google Cloud Vision client library
from google.cloud import vision

def perform_ocr_on_image_bytes(image_bytes: bytes) -> str:
    """
    Sends image data to Google Cloud Vision API and returns the detected text.
    
    Args:
        image_bytes: The raw byte content of an image (PNG, JPEG, etc.).
        
    Returns:
        A string containing the text found by OCR.
    """
    try:
        # Create a client to interact with the Vision API
        client = vision.ImageAnnotatorClient()
        
        # Prepare the image for the API
        image = vision.Image(content=image_bytes)
        
        # Perform document text detection, which is optimized for dense text and documents
        response = client.document_text_detection(image=image)
        
        # Check for errors from the API
        if response.error.message:
            raise Exception(f"Vision API Error: {response.error.message}")
            
        # The response contains the full text annotation. We just return it.
        return response.full_text_annotation.text
        
    except Exception as e:
        st.error(f"Error during OCR processing: {e}")
        return ""


def extract_text_from_pdf_with_ocr(file_stream: bytes) -> str:
    """
    Extracts text from a PDF, automatically using OCR for image-based pages.
    This is a hybrid function for efficiency.
    """
    full_text = []
    
    # Open the PDF from the byte stream
    doc = fitz.open(stream=file_stream, filetype="pdf")
    
    # Iterate through each page of the PDF
    for i, page in enumerate(doc):
        # 1. First, try to extract text directly
        text = page.get_text()
        
        # 2. If text is minimal (e.g., less than 50 characters), assume it's an image or scanned page
        if len(text.strip()) < 50:
            st.warning(f"Page {i+1} appears to be a scan. Engaging OCR...")
            
            # Convert the page to a high-resolution image (PNG format)
            # A higher DPI (dots per inch) gives the OCR engine better quality
            pix = page.get_pixmap(dpi=300) 
            img_bytes = pix.tobytes("png")
            
            # 3. Perform OCR on the image bytes
            ocr_text = perform_ocr_on_image_bytes(img_bytes)
            full_text.append(ocr_text)
            
        else:
            # If we found good text, just use that
            full_text.append(text)
            
    doc.close()
    return "\n".join(full_text)


def extract_text_from_file(uploaded_file):
    """
    The main text extraction function, now with OCR capability for PDFs.
    """
    file_type = uploaded_file.type
    file_stream = uploaded_file.read()

    if file_type == "application/pdf":
        # Call our new, powerful PDF processing function
        return extract_text_from_pdf_with_ocr(file_stream)
            
    elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = docx.Document(io.BytesIO(file_stream))
        return "\n".join([para.text for para in doc.paragraphs])
        
    elif file_type == "text/plain":
        return file_stream.decode("utf-8")
        
    else:
        st.error(f"Unsupported file type: {file_type}")
        return None