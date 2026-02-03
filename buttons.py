import tkinter as tk
from tkinter import filedialog
import fitz

def create_file_folder_buttons(parent, app_state, log_message, render_page, selected_function):
    frame = tk.Frame(parent)
    frame.pack(pady=10)

    file_button = tk.Button(frame, text="Select File")
    input_button = tk.Button(frame, text="Select Input Folder")
    output_button = tk.Button(frame, text="Select Output Folder")

    file_button.grid(row=0, column=0, padx=5, pady=5)
    input_button.grid(row=0, column=1, padx=5, pady=5)
    output_button.grid(row=0, column=2, padx=5, pady=5)

    # Hide all buttons initially
    file_button.grid_remove()
    input_button.grid_remove()
    output_button.grid_remove()

    # ---------- Update buttons based on selected function ----------
    def update_buttons():
        file_button.grid_remove()
        input_button.grid_remove()
        output_button.grid_remove()
        func = selected_function.get()
        if func == "PDF Info (Page Count / Preview)":
            file_button.grid()
        elif func in ["Auto-Redlining", "Bulk Renaming"]:
            input_button.grid()
            output_button.grid()

    # Trigger update_buttons when dropdown changes
    selected_function.trace_add("write", lambda *args: update_buttons())

    # ---------- File selection ----------
    def select_file():
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path and app_state:
            app_state.current_pdf_path = file_path
            app_state.pdf_doc = fitz.open(file_path)
            app_state.current_page_index = 0
            app_state.zoom_factor = 1.0
            log_message(f"Loaded file: {file_path.split('/')[-1]} | {len(app_state.pdf_doc)} pages")
            if render_page:
                render_page()
            if hasattr(app_state, 'update_nav_entries'):
                app_state.update_nav_entries()

    # ---------- Input folder selection ----------
    def select_input_folder():
        folder_path = filedialog.askdirectory()
        if folder_path and app_state:
            app_state.input_folder = folder_path
            log_message(f"Selected input folder: {folder_path}")

    # ---------- Output folder selection ----------
    def select_output_folder():
        folder_path = filedialog.askdirectory()
        if folder_path and app_state:
            app_state.output_folder = folder_path
            log_message(f"Selected output folder: {folder_path}")

    # Bind buttons to functions
    file_button.config(command=select_file)
    input_button.config(command=select_input_folder)
    output_button.config(command=select_output_folder)

