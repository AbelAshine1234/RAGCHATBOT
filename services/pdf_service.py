from pypdf import PdfReader

def parse_pdf(filepath):
    reader = PdfReader(filepath)

    pages = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text()

        if text:
            pages.append({
                "page_number": i + 1,
                "text": text
            })

    return pages