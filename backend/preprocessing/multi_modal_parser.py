# backend/preprocessing/multi_modal_parser.py

import os
import pandas as pd
from PyPDF2 import PdfReader # Requires pypdf
from docx import Document # Requires python-docx
from typing import Dict, Any, List

class MultiModalParser:
    def __init__(self):
        print("[MultiModalParser] Initialized.")

    async def parse_document(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Parses various document formats and extracts text, and potentially tables/images.
        Returns a dictionary with 'text_content' and a list of 'tables'.
        """
        text_content = ""
        tables = []

        if file_type == "pdf":
            text_content = self._parse_pdf(file_path)
        elif file_type == "docx":
            text_content = self._parse_docx(file_path)
        elif file_type == "txt":
            text_content = self._parse_txt(file_path)
        elif file_type in ["csv", "xls", "xlsx"]:
            text_content, tables = self._parse_tabular(file_path, file_type)
        elif file_type in ["jpg", "jpeg", "png", "gif", "tiff"]:
            # For images, text extraction will be handled by OCR service
            text_content = "" # Text will be filled by OCR later
        else:
            print(f"[MultiModalParser] Warning: Unsupported file type '{file_type}'. Attempting to read as plain text.")
            try:
                text_content = self._parse_txt(file_path)
            except Exception as e:
                print(f"[MultiModalParser] Error reading unsupported file as text: {e}")

        return {"text_content": text_content, "tables": tables}

    def _parse_pdf(self, file_path: str) -> str:
        text = []
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                text.append(page.extract_text() or "")
        except Exception as e:
            print(f"[MultiModalParser] Error parsing PDF {file_path}: {e}")
        return "\n".join(text)

    def _parse_docx(self, file_path: str) -> str:
        text = []
        try:
            document = Document(file_path)
            for paragraph in document.paragraphs:
                text.append(paragraph.text)
        except Exception as e:
            print(f"[MultiModalParser] Error parsing DOCX {file_path}: {e}")
        return "\n".join(text)

    def _parse_txt(self, file_path: str) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"[MultiModalParser] Error parsing TXT {file_path}: {e}")
            return ""

    def _parse_tabular(self, file_path: str, file_type: str) -> (str, List[Dict[str, Any]]):
        text_content = ""
        tables = []
        try:
            if file_type == "csv":
                df = pd.read_csv(file_path)
            else: # xls, xlsx
                df = pd.read_excel(file_path)
            
            # Convert DataFrame to string for text content
            text_content = df.to_string(index=False)
            
            # Store table as dictionary (e.g., for JSON serialization)
            tables.append({"filename": os.path.basename(file_path), "data": df.to_dict(orient='records')})

        except Exception as e:
            print(f"[MultiModalParser] Error parsing tabular file {file_path}: {e}")
        
        return text_content, tables

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        parser = MultiModalParser()
        
        # Create dummy files for testing
        with open("test.txt", "w") as f: f.write("Hello from a text file.")
        # For PDF and DOCX, you would need actual files or mock their creation
        # For simplicity, we'll skip creation of complex files for now.
        # Example PDF (requires a valid PDF file to exist):
        # with open("test.pdf", "wb") as f: f.write(b"%PDF-1.4...")

        # Test TXT parsing
        parsed_txt = await parser.parse_document("test.txt", "txt")
        print(f"\n--- Parsed TXT ---")
        print(parsed_txt["text_content"])

        # Clean up
        os.remove("test.txt")

    asyncio.run(main())
