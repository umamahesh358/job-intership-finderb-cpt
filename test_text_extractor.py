import unittest
from text_extractor import extract_text_from_pdf, extract_text_from_docx, extract_text
import io
from pypdf import PdfWriter
import docx

class TestTextExtractor(unittest.TestCase):
    def setUp(self):
        # Create a dummy PDF in memory
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        # Note: writing text to pdf using pypdf is complex, we just test if it doesn't crash on an empty one
        self.pdf_bytes = io.BytesIO()
        writer.write(self.pdf_bytes)
        self.pdf_bytes = self.pdf_bytes.getvalue()

        # Create a dummy DOCX in memory
        doc = docx.Document()
        doc.add_paragraph("Hello World")
        self.docx_bytes = io.BytesIO()
        doc.save(self.docx_bytes)
        self.docx_bytes = self.docx_bytes.getvalue()

    def test_extract_docx(self):
        text = extract_text_from_docx(self.docx_bytes)
        self.assertEqual(text, "Hello World")

    def test_extract_fallback(self):
        text = extract_text(b"Hello from txt", "file.txt")
        self.assertEqual(text, "Hello from txt")

if __name__ == '__main__':
    unittest.main()
