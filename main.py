import tkinter as tk
from tkinter import ttk, messagebox
from core import state
from core.redliner import run_auto_redline
from core.pdf_info import get_pdf_info
from core import bulk_renaming
from ui import logger, menu_bar, buttons, navigation
from ui.pdf_canvas import PDFCanvas
import fitz  # PyMuPDF
import os

class QuillApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Quill - Tabbed Version")
        self.root.geometry("1000x700")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)
        self.tabs = {}

        self.log_box, self.log_message = logger.create_logger(self.root, None)
        self.log_message("Quill started successfully!")

        tk.Label(self.root, text="Select a function:", font=("Arial", 12)).pack(pady=5)
        self.options = [
            "PDF Info (Page Count / Preview)",
            "Auto-Redlining",
            "Bulk Renaming",
            "Preprocessing (OpenCV -> PyMuPDF -> Tesseract)"
        ]
        self.selected_function = tk.StringVar(value=self.options[0])
        self.dropdown = ttk.Combobox(self.root, textvariable=self.selected_function, values=self.options, state="readonly")
        self.dropdown.pack(pady=5)
        self.dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_buttons())

        buttons_frame = tk.Frame(self.root)
        buttons_frame.pack(pady=5)
        tk.Button(buttons_frame, text="Run", bg="#4CAF50", fg="white", command=self.run_selected_function).pack(side="left", padx=5)
        tk.Button(buttons_frame, text="Exit", command=self.root.destroy).pack(side="left", padx=5)

        menu_bar.create_menu_bar(
            self.root,
            self,
            pdf_canvas=None,
            render_page=None,
            set_theme=self.set_theme,
            logger_frame=self.log_box  # ✅ Enables View > Show Logger toggle
        )

    def open_pdf(self, file_path):
        tab_frame = tk.Frame(self.notebook)
        tab_frame.pack(fill="both", expand=True)

        app_state = state.AppState(tab_frame)
        app_state.current_pdf_path = file_path
        app_state.current_file_name = os.path.basename(file_path)
        app_state.pdf_doc = fitz.open(file_path)
        app_state.current_page_index = 0
        app_state.log_message = self.log_message

        pdf_canvas = PDFCanvas(tab_frame, app_state, self.log_message)

        def render_page(update_entries=True):
            if app_state.pdf_doc is None:
                return
            if app_state.view_mode == "Page by Page":
                pdf_canvas.render_page(app_state.current_page_index)
            elif app_state.view_mode == "Vertical":
                pdf_canvas.switch_to_vertical()
            if update_entries and hasattr(app_state, 'update_nav_entries'):
                app_state.update_nav_entries()

        app_state.render_page = render_page

        navigation.create_navigation_controls(tab_frame, app_state, pdf_canvas)
        buttons.create_file_folder_buttons(tab_frame, app_state, self.log_message, render_page, self.selected_function)

        tab_title = app_state.current_file_name
        self.notebook.add(tab_frame, text=f"{tab_title} ✕")
        tab_id = self.notebook.tabs()[-1]
        self.tabs[tab_id] = {'frame': tab_frame, 'app_state': app_state, 'pdf_canvas': pdf_canvas}

        self.notebook.bind("<Button-1>", self.handle_tab_close)
        render_page()

    def handle_tab_close(self, event):
        x, y = event.x, event.y
        for index in range(len(self.notebook.tabs())):
            tab_bbox = self.notebook.bbox(index)
            if tab_bbox and tab_bbox[0] <= x <= tab_bbox[0] + tab_bbox[2]:
                tab_text = self.notebook.tab(index, "text")
                if tab_text.endswith("✕") and x >= tab_bbox[0] + tab_bbox[2] - 20:
                    self.notebook.forget(index)
                    break

    def update_buttons(self):
        current_tab = self.notebook.select()
        if current_tab in self.tabs:
            app_state = self.tabs[current_tab]['app_state']
            if hasattr(app_state, 'update_buttons'):
                app_state.update_buttons()

    def run_selected_function(self):
        current_tab = self.notebook.select()
        if current_tab not in self.tabs:
            self.log_message("No PDF tab selected.")
            return

        app_state = self.tabs[current_tab]['app_state']
        choice = self.selected_function.get()

        if choice == "PDF Info (Page Count / Preview)":
            if app_state.pdf_doc and app_state.current_pdf_path:
                try:
                    info = get_pdf_info(app_state.current_pdf_path)
                    message = f"Total Pages: {info['total_pages']}\n\n"
                    for size, count in info["counts"].items():
                        message += f"{size}: {count} page(s)\n"
                    messagebox.showinfo("PDF Info", message)
                    self.log_message("PDF Info retrieved successfully.")
                except Exception as e:
                    self.log_message(f"Error retrieving PDF Info: {e}")
            else:
                self.log_message("No PDF loaded.")

        elif choice == "Auto-Redlining":
            if not app_state.input_folder:
                self.log_message("Please select an input folder first.")
                return
            self.log_message(f"Running Auto-Redlining on: {app_state.input_folder}")
            try:
                processed_files, temp_folder = run_auto_redline(app_state.input_folder, app_state.output_folder)
                app_state.processed_files = processed_files
                app_state.temp_folder = temp_folder
                self.log_message("Auto-Redlining completed successfully.")
                if processed_files:
                    app_state.current_pdf_path = processed_files[0]
                    app_state.current_file_name = os.path.basename(processed_files[0])
                    self.root.title(f"Quill - {app_state.current_file_name}")
                    app_state.pdf_doc = fitz.open(processed_files[0])
                    app_state.current_page_index = 0
                    app_state.render_page()
            except Exception as e:
                self.log_message(f"Error during Auto-Redlining: {e}")

        elif choice == "Bulk Renaming":
            if not app_state.input_folder or not app_state.output_folder:
                self.log_message("Please select both input and output folders first.")
                return
            self.log_message(f"Running Bulk Renaming on: {app_state.input_folder}")
            try:
                bulk_renaming.run_bulk_rename(app_state.input_folder, app_state.output_folder)
                self.log_message("Bulk Renaming completed successfully.")
            except Exception as e:
                self.log_message(f"Error during Bulk Renaming: {e}")

        elif choice == "Preprocessing (OpenCV -> PyMuPDF -> Tesseract)":
            self.log_message("Preprocessing placeholder invoked.")
            placeholder_msg = (
                "Preprocessing pipeline (placeholder)\n\n"
                "Planned steps:\n"
                "  1) Preprocess images with OpenCV (deskew, denoise, binarize)\n"
                "  2) Use PyMuPDF for page/image extraction and text checks\n"
                "  3) Run Tesseract OCR on flagged image regions\n\n"
                "This is currently a placeholder. To implement:\n"
                "  - Create core.preprocessor with a function like:\n"
                "    run_preprocessing(input_folder, output_folder)\n"
                "  - Add image preview and OCR result display"
            )
            messagebox.showinfo("Preprocessing", placeholder_msg)

    def set_theme(self, mode):
        pass

if __name__ == "__main__":
    root = tk.Tk()
    app = QuillApp(root)
    root.mainloop()