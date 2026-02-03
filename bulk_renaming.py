import os
import shutil
import re
from tkinter import messagebox

def run_bulk_rename(input_folder, output_folder):
    """Bulk rename PDFs by removing prefixes/revisions and appending _LEGACY."""
    if not os.path.exists(input_folder):
        messagebox.showerror("Error", f"Input folder not found:\n{input_folder}")
        return []

    os.makedirs(output_folder, exist_ok=True)
    renamed_count = 0
    processed_files = []

    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".pdf"):
            input_path = os.path.join(input_folder, filename)
            base_name = os.path.splitext(filename)[0]

            # 1. Remove "SAT-" prefix if present
            if base_name.startswith("SAT-"):
                base_name = base_name[4:]

            # 2. Remove revision suffix (_A, _A_a, _A.00, etc.)
            base_name = re.sub(r'_[A-Za-z](?:_[A-Za-z]|\.\d+)?$', '', base_name)

            # 3. Add _LEGACY suffix
            new_filename = f"{base_name}_LEGACY.pdf"
            output_path = os.path.join(output_folder, new_filename)

            shutil.copy2(input_path, output_path)
            processed_files.append(output_path)
            renamed_count += 1

    messagebox.showinfo("Bulk Rename Complete",
                        f"Renamed {renamed_count} PDF(s) successfully.\n\n"
                        f"Output folder:\n{output_folder}")
    
    return processed_files
