
# core/combine_pdfs.py

from pathlib import Path
from typing import Callable, List, Optional
import re
from PyPDF2 import PdfMerger, PdfReader

def _log(logger: Optional[Callable[[str], None]], msg: str) -> None:
    if logger:
        logger(msg)
    else:
        print(msg)

def _natural_key(s: str):
    """Natural sort key: file-10.pdf after file-2.pdf."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def _find_pdfs(input_folder: Path, recursive: bool) -> List[Path]:
    if not input_folder.exists():
        return []
    pattern = "**/*.pdf" if recursive else "*.pdf"
    return [p for p in input_folder.glob(pattern) if p.is_file()]

def combine_pdfs(
    input_folder: Path,
    output_folder: Path,
    output_filename: str = "combined.pdf",
    sort_mode: str = "alpha",     # "alpha" | "natural" | "mtime"
    recursive: bool = False,
    logger: Optional[Callable[[str], None]] = None,
) -> Path:
    """
    Combine all PDFs from input_folder into one, saved at output_folder/output_filename.

    - sort_mode: "alpha" (default), "natural" (human-friendly), or "mtime" (modified time).
    - recursive: include PDFs from subfolders if True.
    - logger: callable that accepts str (integrates with app logger).

    Returns: Path to the combined PDF.
    Raises: ValueError if no PDFs found; Exception for write failures.
    """
    _log(logger, f"[Combine PDFs] Starting merge...")
    _log(logger, f"[Combine PDFs] Input: {input_folder}")
    _log(logger, f"[Combine PDFs] Output: {output_folder} / {output_filename}")
    _log(logger, f"[Combine PDFs] Options: sort_mode={sort_mode}, recursive={recursive}")

    pdf_paths = _find_pdfs(input_folder, recursive)

    if not pdf_paths:
        raise ValueError("No PDF files found in the selected input folder.")

    # Sorting strategy
    if sort_mode == "natural":
        pdf_paths.sort(key=lambda p: _natural_key(p.name))
    elif sort_mode == "mtime":
        pdf_paths.sort(key=lambda p: p.stat().st_mtime)
    else:
        pdf_paths.sort(key=lambda p: p.name.lower())

    _log(logger, f"[Combine PDFs] Found {len(pdf_paths)} PDF(s).")
    for i, p in enumerate(pdf_paths, start=1):
        _log(logger, f"  ({i}/{len(pdf_paths)}) {p}")

    # Ensure output folder exists
    output_folder.mkdir(parents=True, exist_ok=True)
    out_path = output_folder / output_filename

    merger = PdfMerger(strict=False)
    skipped = []

    # Append PDFs (skip encrypted)
    for p in pdf_paths:
        try:
            reader = PdfReader(str(p), strict=False)
            if reader.is_encrypted:
                try:
                    reader.decrypt("")  # attempt empty password
                except Exception:
                    skipped.append(p)
                    _log(logger, f"  [SKIP] Encrypted or unreadable: {p.name}")
                    continue
            # Use the path for append so we don't keep file handles open
            merger.append(str(p))
        except Exception as e:
            skipped.append(p)
            _log(logger, f"  [SKIP] Failed to append {p.name}: {e}")

    total_appended = len(pdf_paths) - len(skipped)
    if total_appended == 0:
        raise RuntimeError("All PDFs failed to append. No output generated.")

    # Write output
    try:
        merger.write(str(out_path))
        _log(logger, f"[Combine PDFs] ✅ Saved: {out_path}")
    finally:
        merger.close()

    if skipped:
        _log(logger, f"[Combine PDFs] ⚠️ Skipped {len(skipped)} file(s):")
        for p in skipped:
            _log(logger, f"  - {p.name}")

    return out_path
