# core/state.py

class AppState:
    def __init__(self, root):
        self.root = root
        self.pdf_doc = None
        self.current_pdf_path = None   # Store the path of the currently opened PDF
        self.current_page_index = 0
        self.zoom_factor = 1.0
        self.pdf_image_on_canvas = None
        self.current_theme = "Light"
        self.view_mode = "Page by Page"

        # ---------- Pan Tool State ----------
        self.active_tool = "pan"  # Options: "pan", "draw"

        # ---------- Drawing Tool State ----------
        self.drawing_mode = None       # Options: "pen", "line", "rectangle", "eraser"
        self.drawings = []             # Store drawn items (optional for undo/redo)
        self.current_draw = None       # Temporary reference to the shape being drawn
        self.start_x = None            # Starting X coordinate for drawing
        self.start_y = None            # Starting Y coordinate for drawing

        self.log_message = None

        # Folders used by various functions
        self.input_folder = None       # For Auto-Redlining & Bulk Renaming
        self.output_folder = None      # For Auto-Redlining & Bulk Renaming

        # Store processed files for display or navigation
        self.processed_files = []

        # Temporary folder created by Auto-Redlining (if needed)
        self.temp_folder = None

        # ---------- Rendering-related attributes ----------
        self.rendered_images = {}      # key: page_index, value: (PhotoImage, canvas_obj)
        self.page_offsets = []         # y-coordinate for top of each page
        self.canvas_width = 0
        self.canvas_height = 0
        self.VERTICAL_PREVIEW_SCALE = 0.4  # 40% of full res
        self.BUFFER_PAGES = 1              # pages to preload above/below viewport
        self.current_file_name = None      # name of the currently opened PDF