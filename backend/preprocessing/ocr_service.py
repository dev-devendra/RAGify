# backend/preprocessing/ocr_service.py

import os
from PIL import Image # Requires Pillow
import pytesseract # Requires pytesseract
from typing import Dict, Any

class OCRService:
    def __init__(self):
        # Ensure Tesseract is installed and in your PATH, or specify tesseract_cmd
        # pytesseract.pytesseract.tesseract_cmd = '/usr/local/bin/tesseract' # Example path
        print("[OCRService] Initialized. Make sure Tesseract-OCR is installed and configured.")

    async def process_image_for_text(self, image_path: str) -> str:
        """Extracts text from an image file using Tesseract OCR."""
        print(f"[OCRService] Processing image {image_path} for text extraction...")
        try:
            img = Image.open(image_path)
            text = pytesseract.image_to_string(img)
            print(f"[OCRService] Extracted text from {image_path} (first 100 chars): {text[:100]}...")
            return text
        except FileNotFoundError:
            print(f"[OCRService] Error: Image file not found at {image_path}")
            return ""
        except Exception as e:
            print(f"[OCRService] Error during OCR processing of {image_path}: {e}")
            return ""

    async def process_pdf_for_ocr_text(self, pdf_path: str) -> str:
        """Extracts text from a scanned PDF using Tesseract OCR. 
        Note: This is a basic implementation and might require more advanced techniques
        for complex multi-page PDFs or PDFs with mixed content.
        """
        print(f"[OCRService] Processing PDF {pdf_path} for OCR text extraction (assuming scanned)...")
        try:
            # PyTesseract can directly process PDFs for OCR if it's a scanned PDF
            # Note: This might convert each page to an image internally.
            text = pytesseract.image_to_string(Image.open(pdf_path))
            print(f"[OCRService] Extracted OCR text from {pdf_path} (first 100 chars): {text[:100]}...")
            return text
        except Exception as e:
            print(f"[OCRService] Error during OCR processing of PDF {pdf_path}: {e}")
            return ""

# Example Usage
if __name__ == "__main__":
    import asyncio
    import uuid
    from PIL import Image, ImageDraw, ImageFont

    async def main():
        ocr_service = OCRService()
        
        # Create a dummy image file with text for testing
        dummy_image_path = f"test_image_{uuid.uuid4()}.png"
        try:
            img = Image.new('RGB', (200, 100), color = (255, 255, 255))
            d = ImageDraw.Draw(img)
            # Use a default font or specify a path to a .ttf font file
            try:
                fnt = ImageFont.truetype("arial.ttf", 20) # This might require font installation
            except IOError:
                fnt = ImageFont.load_default()
                print("Using default font. For better results, install 'arial.ttf' or similar.")
            
            d.text((10,10), "Hello OCR!", fill=(0,0,0), font=fnt)
            img.save(dummy_image_path)

            # Test image OCR
            extracted_text_img = await ocr_service.process_image_for_text(dummy_image_path)
            print(f"\n--- OCR Text from Image ---")
            print(extracted_text_img)

            # Test PDF OCR (requires a scanned PDF or a generated image PDF)
            # For simplicity, we'll use the image as if it were a single-page scanned PDF
            # In a real scenario, you'd have a PDF file.
            # extracted_text_pdf = await ocr_service.process_pdf_for_ocr_text(dummy_image_path) # Pass a real PDF here
            # print(f"\n--- OCR Text from PDF ---")
            # print(extracted_text_pdf)

        except Exception as e:
            print(f"An error occurred during example execution: {e}")
        finally:
            if os.path.exists(dummy_image_path):
                os.remove(dummy_image_path)

    asyncio.run(main())
