import fitz  # PyMuPDF
from PIL import Image, ImageTk

def render_page(app_state, canvas, page_index, log_message=None):
    """Render a single page in Page-by-Page mode."""
    if app_state.pdf_doc is None:
        return

    page = app_state.pdf_doc[page_index]
    mat = fitz.Matrix(app_state.zoom_factor, app_state.zoom_factor)
    pix = page.get_pixmap(matrix=mat)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    app_state.pdf_image_on_canvas = ImageTk.PhotoImage(img)

    canvas.delete("all")
    app_state.rendered_images = {}
    obj = canvas.create_image(0, 0, anchor="nw", image=app_state.pdf_image_on_canvas)
    app_state.rendered_images[page_index] = (app_state.pdf_image_on_canvas, obj)
    canvas.config(scrollregion=(0, 0, pix.width, pix.height))
    app_state.canvas_width = pix.width
    app_state.canvas_height = pix.height

    if log_message:
        log_message(
            f"Displaying page {page_index+1} of {len(app_state.pdf_doc)} | "
            f"Zoom: {app_state.zoom_factor*100:.0f}%"
        )

def compute_page_offsets(app_state, canvas):
    """Compute vertical offsets for each page in Vertical mode."""
    app_state.page_offsets = []
    y_offset = 0
    for page in app_state.pdf_doc:
        height = int(page.rect.height * app_state.zoom_factor * app_state.VERTICAL_PREVIEW_SCALE) + 10
        app_state.page_offsets.append(y_offset)
        y_offset += height

    if app_state.page_offsets:
        total_height = app_state.page_offsets[-1] + int(app_state.pdf_doc[-1].rect.height * app_state.zoom_factor * app_state.VERTICAL_PREVIEW_SCALE) + 10
        max_width = max(int(p.rect.width * app_state.zoom_factor * app_state.VERTICAL_PREVIEW_SCALE) for p in app_state.pdf_doc)
        canvas.config(scrollregion=(0, 0, max_width, total_height))

def update_visible_pages(app_state, canvas, log_message=None):
    """Render only the visible pages in Vertical mode."""
    if app_state.pdf_doc is None or not app_state.page_offsets:
        compute_page_offsets(app_state, canvas)

    y0 = canvas.canvasy(0)
    y1 = canvas.canvasy(canvas.winfo_height())

    start_index, end_index = 0, 0
    for i, y_top in enumerate(app_state.page_offsets):
        y_bottom = y_top + int(app_state.pdf_doc[i].rect.height * app_state.zoom_factor * app_state.VERTICAL_PREVIEW_SCALE) + 10
        if y_bottom >= y0:
            start_index = max(0, i - app_state.BUFFER_PAGES)
            break
    for i, y_top in reversed(list(enumerate(app_state.page_offsets))):
        if y_top <= y1:
            end_index = min(len(app_state.pdf_doc)-1, i + app_state.BUFFER_PAGES)
            break

    for idx in list(app_state.rendered_images.keys()):
        if idx < start_index or idx > end_index:
            canvas.delete(app_state.rendered_images[idx][1])
            del app_state.rendered_images[idx]

    for i in range(start_index, end_index + 1):
        if i not in app_state.rendered_images:
            page = app_state.pdf_doc[i]
            scale = app_state.zoom_factor * app_state.VERTICAL_PREVIEW_SCALE
            mat = fitz.Matrix(scale, scale)
            pix = page.get_pixmap(matrix=mat)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            img_tk = ImageTk.PhotoImage(img)
            y_offset = app_state.page_offsets[i]
            obj = canvas.create_image(0, y_offset, anchor="nw", image=img_tk)
            app_state.rendered_images[i] = (img_tk, obj)

    if log_message:
        log_message(f"Visible pages updated: {start_index+1}-{end_index+1}")