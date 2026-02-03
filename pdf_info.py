import fitz  # PyMuPDF

def get_pdf_info(pdf_path):
    """Extracts page count and sheet size info from a PDF."""
    doc = fitz.open(pdf_path)

    # Standard sheet sizes (inches)
    STANDARD_SIZES = {
        "A": (8.5, 11),
        "B": (11, 17),
        "C": (17, 22),
        "D": (22, 34),
        "Letter": (8.5, 11),  # alias of A
    }
    tolerance = 0.25  # +/- inches tolerance for matching

    size_counts = {}
    page_sizes = []

    for page in doc:
        rect = page.rect
        width_in = rect.width / 72.0   # points → inches
        height_in = rect.height / 72.0

        matched = None
        for name, (w, h) in STANDARD_SIZES.items():
            if (
                abs(width_in - w) <= tolerance and abs(height_in - h) <= tolerance
            ) or (
                abs(width_in - h) <= tolerance and abs(height_in - w) <= tolerance
            ):
                matched = name
                break

        if not matched:
            matched = f"Custom ({width_in:.2f} x {height_in:.2f} in)"

        page_sizes.append(matched)
        size_counts[matched] = size_counts.get(matched, 0) + 1

    doc.close()

    return {
        "total_pages": len(page_sizes),
        "page_sizes": page_sizes,
        "counts": size_counts
    }
