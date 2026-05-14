import PyPDF2

MAX_PDF_BYTES = 5_000_000  # 5 MB
MAX_PAGES = 20


class PDFTooLargeError(ValueError):
    pass


class PDFUnreadableError(ValueError):
    pass


def extract_text_from_pdf(file):
    """Extract text from an uploaded PDF with size and page caps.

    Raises PDFTooLargeError or PDFUnreadableError on rejected input.
    """
    size = getattr(file, "size", None)
    if size is not None and size > MAX_PDF_BYTES:
        raise PDFTooLargeError(
            f"PDF is {size / 1_000_000:.1f} MB (max {MAX_PDF_BYTES // 1_000_000} MB)."
        )

    try:
        reader = PyPDF2.PdfReader(file)
    except Exception as e:
        raise PDFUnreadableError("Could not read the PDF (file may be corrupt or encrypted).") from e

    if len(reader.pages) > MAX_PAGES:
        raise PDFTooLargeError(f"PDF has {len(reader.pages)} pages (max {MAX_PAGES}).")

    text_parts = []
    for page in reader.pages:
        try:
            text_parts.append(page.extract_text() or "")
        except Exception:
            continue

    text = "\n".join(text_parts).strip()
    if not text:
        raise PDFUnreadableError(
            "No text could be extracted (the PDF may be a scanned image)."
        )
    return text
