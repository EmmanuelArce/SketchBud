import fitz  # PyMuPDF
import os
import tempfile

# Constants
PAGE_MARGIN_MM = 10
STRIKE_COLOR = (1, 0, 0)  # Red (annotation stroke color)
STRIKE_WIDTH = 2  # You can bump to 2.75 if you want thicker strikes

# Keywords to strike through
redact_words = [
    "3M", "3M.", "3M's",
    "KCI", "KCI.", "KCI's",
    "3M+KCI", "3M/KCI"
]

# Table keyword to strike-through
table_redact_word = "I.D."

# --- Utility Functions ---

def mm_to_points(mm):
    return mm * 2.83465


def draw_strike_through(page, rect, color=STRIKE_COLOR, width=STRIKE_WIDTH):
    """
    Add a strike-through as a line annotation instead of drawing directly
    on the page. This keeps the redline as an editable annotation.
    """
    try:
        y_mid = (rect.y0 + rect.y1) / 2

        annot = page.add_line_annot(
            (rect.x0, y_mid),
            (rect.x1, y_mid)
        )
        annot.set_colors(stroke=color)
        annot.set_border(width=width)
        annot.update()
    except Exception as e:
        print(f"Error adding strike-through annotation: {e}")


def is_within_margin(rect, page_size, margin_mm=PAGE_MARGIN_MM):
    try:
        margin_pts = mm_to_points(margin_mm)
        x0, y0, x1, y1 = rect
        return (
            x0 > margin_pts and
            y0 > margin_pts and
            x1 < (page_size[0] - margin_pts) and
            y1 < (page_size[1] - margin_pts)
        )
    except Exception as e:
        print(f"Error checking margin: {e}")
        return False


def redact_tables(page, keyword=table_redact_word):
    """
    Strike table cells containing the keyword using line annotations.
    """
    try:
        shapes = page.get_drawings()
        page_size = page.rect
        for shape in shapes:
            if shape.get("type") == "rect":
                rect = fitz.Rect(shape["bbox"])
                if not is_within_margin(rect, page_size):
                    continue
                cell_text = page.get_textbox(rect).strip()
                if cell_text == keyword:
                    draw_strike_through(page, rect)
    except Exception as e:
        print(f"Error redacting tables: {e}")


def strike_text_blocks(page, words=redact_words):
    """
    Search for target words and add strike-through annotations across each match.
    """
    try:
        for word in words:
            instances = page.search_for(word)
            for inst in instances:
                draw_strike_through(page, fitz.Rect(inst.x0, inst.y0, inst.x1, inst.y1))
    except Exception as e:
        print(f"Error striking text blocks: {e}")


def detect_sheet_size(rect):
    """
    Detect standard sheet size (B, C, D) based on page dimensions.
    """
    try:
        width_in = rect.width / 72.0
        height_in = rect.height / 72.0
        STANDARD_SIZES = {
            "B": (11, 17),
            "C": (18, 24),
            "D": (24, 36),
        }
        tolerance = 0.25
        for name, (w, h) in STANDARD_SIZES.items():
            if (
                abs(width_in - w) <= tolerance and abs(height_in - h) <= tolerance
            ) or (
                abs(width_in - h) <= tolerance and abs(height_in - w) <= tolerance
            ):
                return name
    except Exception as e:
        print(f"Error detecting sheet size: {e}")
    return None


def draw_logo_cross(page, sheet_size):
    """
    Add the logo X and ECO line as annotations instead of drawn lines.
    """
    try:
        cross_params = {
            "B": {
                "width": 90, "height": 60, "x_shift": 10, "y_offset": 110,
                "eco_width_factor": 1.4, "eco_y_offset": 16, "eco_x_shift_factor": 9
            },
            "C": {
                "width": 90, "height": 60, "x_shift": 30, "y_offset": 135,
                "eco_width_factor": 1.4, "eco_y_offset": 13, "eco_x_shift_factor": 9.15
            },
            "D": {
                "width": 90, "height": 60, "x_shift": 15, "y_offset": 140,
                "eco_width_factor": 1.4, "eco_y_offset": 13, "eco_x_shift_factor": 9.15
            }
        }
        if sheet_size not in cross_params:
            return

        params = cross_params[sheet_size]
        page_width = page.rect.width
        page_height = page.rect.height

        x_center = page_width - params["y_offset"] + params["x_shift"]
        y_center = page_height - params["y_offset"]

        half_width = params["width"] / 2
        half_height = params["height"] / 2

        # Logo cross (two line annotations)
        annot1 = page.add_line_annot(
            (x_center - half_width, y_center - half_height),
            (x_center + half_width, y_center + half_height)
        )
        annot1.set_colors(stroke=STRIKE_COLOR)
        annot1.set_border(width=STRIKE_WIDTH)
        annot1.update()

        annot2 = page.add_line_annot(
            (x_center - half_width, y_center + half_height),
            (x_center + half_width, y_center - half_height)
        )
        annot2.set_colors(stroke=STRIKE_COLOR)
        annot2.set_border(width=STRIKE_WIDTH)
        annot2.update()

        # ECO line (annotation)
        eco_width = params["width"] * params["eco_width_factor"]
        eco_y = y_center + half_height + params["eco_y_offset"]
        eco_x_start = x_center - (params["width"] * params["eco_x_shift_factor"])
        eco_x_end = eco_x_start + eco_width

        eco_annot = page.add_line_annot(
            (eco_x_start, eco_y),
            (eco_x_end, eco_y)
        )
        eco_annot.set_colors(stroke=STRIKE_COLOR)
        eco_annot.set_border(width=STRIKE_WIDTH)
        eco_annot.update()

    except Exception as e:
        print(f"Error drawing logo cross or ECO line annotations: {e}")


def process_pdf(input_path, output_path):
    """
    Process a single PDF:
    - Strike target text
    - Redact table cells
    - Add logo cross and ECO line
    All using annotations, and save to output_path.
    """
    try:
        doc = fitz.open(input_path)
        for page_num, page in enumerate(doc, start=1):
            print(f"Processing page {page_num} of {os.path.basename(input_path)}...")
            strike_text_blocks(page)
            redact_tables(page)
            sheet_size = detect_sheet_size(page.rect)
            draw_logo_cross(page, sheet_size)
        doc.save(output_path)
        print(f"Saved redlined PDF: {os.path.basename(output_path)}")
    except Exception as e:
        print(f"Error processing PDF {input_path}: {e}")


def run_auto_redline(input_folder, output_folder=None):
    """
    Entry point used by the application:
    - Reads PDFs from input_folder
    - Writes *_Redline.pdf to output_folder
    - Returns (processed_files, output_folder)
    """
    if output_folder is None:
        output_folder = tempfile.mkdtemp(prefix="quill_auto_redline_")

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    processed_files = []

    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".pdf"):
            input_path = os.path.join(input_folder, filename)
            base_name = os.path.splitext(filename)[0]
            output_path = os.path.join(output_folder, f"{base_name}_Redline.pdf")
            process_pdf(input_path, output_path)
            processed_files.append(output_path)

    return processed_files, output_folder