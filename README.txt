Code Structure/Hierarchy
=============================

project_root/
│
├── main.py                 # Entry point of the application; initializes GUI, tabs, logger, and menu bar
├── README.md               # High-level architecture overview (this file)
├── Changelog.txt           # Full chronological version history (formerly inside README)
├── Pipeline.txt            # High-level processing pipeline documentation (formerly inside README)
├── requirements.txt        # Python dependencies (tkinter, PyMuPDF, Pillow, OpenCV, Tesseract OCR, etc.)
│
├── core/                   # Core logic and state management
│   ├── state.py            # Application-wide state object (page index, zoom, view mode, tools, folders, etc.)
│   ├── pdf_info.py         # Extracts page count & engineering sheet sizes from PDFs
│   ├── redliner.py         # Auto-Redlining: keyword strikes, table cell redaction, logo/ECO line generation
│   ├── bulk_renaming.py    # Bulk rename engine; cleans filenames and appends _LEGACY
│   ├── combine_pdfs.py     # Merges multiple PDFs; supports alpha, natural, & mtime sorting + recursive scanning
│   ├── preprocessing.py    # Full OpenCV preprocessing + Tesseract OCR pipeline (page → image → processed → text)
│   ├── loader.py           # Placeholder for future core-level loading helpers
│   └── navigation.py       # Placeholder for future core-level navigation helpers
│
├── ui/                     # User interface components (Tkinter)
│   ├── pdf_canvas.py       # Main PDF canvas; page-by-page rendering, vertical lazy loading, zoom, pan, drawing tools
│   ├── navigation.py       # Navigation bar (Prev/Next, View Mode, Page entry, Zoom entry, Scroll bindings)
│   ├── buttons.py          # Context-aware file/folder selection buttons based on active function
│   ├── logger.py           # Logger text widget + log_message callback; toggled via View menu
│   ├── menu_bar.py         # Application menu bar (File, View, Settings)
│   ├── drawing_tools.py    # Drawing overlay manager (pen, line, rectangle tools) — WIP
│   └── settings_window.py  # Settings popup window (theme selector; expandable for future preferences)
│
├── pdf_logic/              # PDF rendering and layout engine
│   ├── renderer.py         # Renders pages; zoom application; vertical-mode offsets; visible-page caching
│   ├── loader.py           # Placeholder for low-level loading utilities
│   └── navigation.py       # Placeholder for rendering-level navigation helpers
│
└── assets/                 # Icons, images, and sample PDFs used by the application