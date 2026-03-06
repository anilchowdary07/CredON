"""
ocr_engine.py – OCR pipeline for image-based PDFs and scanned documents.

Uses pytesseract + Pillow. Falls back gracefully if tesseract is not installed.
"""
from __future__ import annotations

import io
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

try:
    import pytesseract
    from PIL import Image
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    logger.warning("pytesseract / Pillow not installed – OCR disabled")

try:
    import fitz  # PyMuPDF
    FITZ_AVAILABLE = True
except ImportError:
    FITZ_AVAILABLE = False


# ── DPI for rendering PDF pages to images ────────────────────────────────────
OCR_DPI = 300
TESSERACT_CONFIG = r"--oem 3 --psm 6"   # LSTM OCR engine, uniform text block


def _render_pdf_pages(pdf_path: str) -> List[Image.Image]:
    """Render each page of a PDF to a PIL Image at OCR_DPI."""
    if not FITZ_AVAILABLE:
        raise RuntimeError("PyMuPDF (fitz) required for PDF page rendering.")
    doc = fitz.open(pdf_path)
    images: List[Image.Image] = []
    zoom = OCR_DPI / 72  # 72 DPI is PDF default
    mat = fitz.Matrix(zoom, zoom)
    for page in doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img_data = pix.tobytes("png")
        images.append(Image.open(io.BytesIO(img_data)))
    doc.close()
    return images


def _preprocess_image(img: Image.Image) -> Image.Image:
    """Convert to greyscale and binarize for better OCR accuracy."""
    img = img.convert("L")  # Greyscale
    # Simple threshold binarization
    threshold = 128
    img = img.point(lambda x: 255 if x > threshold else 0, "1")
    return img


def ocr_pdf(pdf_path: str, preprocess: bool = True) -> Dict:
    """
    Run OCR on every page of an image-based PDF.

    Returns:
        {
            "text": full extracted text (all pages joined),
            "page_texts": [text per page],
            "confidence": average confidence (if available),
            "pages": int,
        }
    """
    if not TESSERACT_AVAILABLE:
        return {
            "text": "",
            "page_texts": [],
            "confidence": 0.0,
            "pages": 0,
            "error": "pytesseract not installed",
        }

    if not FITZ_AVAILABLE:
        return {
            "text": "",
            "page_texts": [],
            "confidence": 0.0,
            "pages": 0,
            "error": "PyMuPDF not installed – cannot render PDF pages",
        }

    images = _render_pdf_pages(pdf_path)
    page_texts: List[str] = []
    confidences: List[float] = []

    for img in images:
        if preprocess:
            img = _preprocess_image(img)
        try:
            # Get detailed data including confidence
            data = pytesseract.image_to_data(
                img, config=TESSERACT_CONFIG, output_type=pytesseract.Output.DICT
            )
            words = [w for w, c in zip(data["text"], data["conf"]) if int(c) > 0]
            conf_vals = [float(c) for c in data["conf"] if int(c) > 0]
            page_text = " ".join(words)
            page_texts.append(page_text)
            if conf_vals:
                confidences.append(sum(conf_vals) / len(conf_vals))
        except Exception as exc:
            logger.error("OCR failed on page: %s", exc)
            page_texts.append("")

    avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

    return {
        "text": "\n".join(page_texts),
        "page_texts": page_texts,
        "confidence": round(avg_conf, 2),
        "pages": len(images),
    }


def ocr_image(image_path: str) -> Dict:
    """
    Run OCR on a single image file (PNG, JPEG, TIFF, etc.).
    """
    if not TESSERACT_AVAILABLE:
        return {"text": "", "confidence": 0.0, "error": "pytesseract not installed"}

    img = Image.open(image_path)
    img = _preprocess_image(img)

    try:
        text = pytesseract.image_to_string(img, config=TESSERACT_CONFIG)
        data = pytesseract.image_to_data(img, config=TESSERACT_CONFIG,
                                         output_type=pytesseract.Output.DICT)
        conf_vals = [float(c) for c in data["conf"] if int(c) > 0]
        avg_conf = sum(conf_vals) / len(conf_vals) if conf_vals else 0.0
        return {"text": text, "confidence": round(avg_conf, 2)}
    except Exception as exc:
        logger.error("OCR image failed: %s", exc)
        return {"text": "", "confidence": 0.0, "error": str(exc)}


def detect_scanned_pdf(pdf_path: str, text_char_threshold: int = 50) -> bool:
    """
    Heuristic: if a PDF has fewer than `text_char_threshold` characters of
    native text per page, it is likely a scanned document and needs OCR.
    """
    if not FITZ_AVAILABLE:
        return False
    doc = fitz.open(pdf_path)
    total_chars = sum(len(page.get_text("text")) for page in doc)
    pages = doc.page_count
    doc.close()
    avg_chars = total_chars / max(pages, 1)
    return avg_chars < text_char_threshold


def smart_extract(pdf_path: str) -> Dict:
    """
    Auto-detect whether OCR is needed.
    - If native text is rich → return it directly.
    - If PDF appears scanned → run OCR pipeline.
    """
    if detect_scanned_pdf(pdf_path):
        logger.info("Scanned PDF detected – running OCR on %s", pdf_path)
        return {**ocr_pdf(pdf_path), "ocr_used": True}
    else:
        # Native text extraction (faster)
        if FITZ_AVAILABLE:
            doc = fitz.open(pdf_path)
            text = "\n".join(page.get_text("text") for page in doc)
            pages = doc.page_count
            doc.close()
            return {"text": text, "page_texts": [], "confidence": 1.0,
                    "pages": pages, "ocr_used": False}
        return {"text": "", "pages": 0, "confidence": 0.0, "ocr_used": False,
                "error": "PyMuPDF not available"}
