# core/preprocessing.py
import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import pytesseract
import os

def pdf_to_images(pdf_path, zoom_factor=2.0, log_message=None):
    """
    Converts each page of a PDF into a processed OpenCV image.
    Args:
        pdf_path (str): Path to PDF file.
        zoom_factor (float): Scaling factor for higher resolution rendering.
        log_message (func, optional): Logging callback.
    Returns:
        List of OpenCV images.
    """
    images = []
    if log_message:
        log_message(f"Opening PDF: {pdf_path}")

    try:
        pdf_doc = fitz.open(pdf_path)
    except Exception as e:
        if log_message:
            log_message(f"Error opening PDF: {e}")
        return images

    for i, page in enumerate(pdf_doc):
        mat = fitz.Matrix(zoom_factor, zoom_factor)
        pix = page.get_pixmap(matrix=mat)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

        # ---------- Preprocessing ----------
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        # Adaptive thresholding for better OCR results
        processed = cv2.adaptiveThreshold(gray, 255,
                                          cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                          cv2.THRESH_BINARY, 11, 2)
        images.append(processed)

        if log_message:
            log_message(f"Processed page {i+1}/{len(pdf_doc)}")

    if log_message:
        log_message("PDF conversion to images completed.")

    return images

def ocr_image(cv_img, lang='eng', log_message=None):
    """
    Runs Tesseract OCR on a preprocessed OpenCV image.
    Args:
        cv_img: OpenCV image (grayscale or binary)
        lang: OCR language
        log_message: optional logging callback
    Returns:
        Extracted text (str)
    """
    pil_img = Image.fromarray(cv_img)
    try:
        text = pytesseract.image_to_string(pil_img, lang=lang)
        if log_message:
            log_message(f"OCR extracted {len(text)} characters")
        return text
    except Exception as e:
        if log_message:
            log_message(f"OCR error: {e}")
        return ""

def preprocess_pdf(pdf_path, log_message=None):
    """
    Full preprocessing pipeline: convert PDF -> images -> OCR text.
    Returns a list of dicts with 'page_index', 'image', 'text'.
    """
    pages = pdf_to_images(pdf_path, log_message=log_message)
    results = []
    for idx, img in enumerate(pages):
        text = ocr_image(img, log_message=log_message)
        results.append({
            "page_index": idx,
            "image": img,
            "text": text
        })
    if log_message:
        log_message(f"Preprocessing pipeline completed for {len(results)} pages")
    return results
