"""
OCR Service for Educational News Aggregator
Uses pytesseract for text extraction from images
"""

import os
from PIL import Image
import pytesseract
from .nlp_service import categorize_text

# Configure Tesseract path for Windows
# Update this path if Tesseract is installed elsewhere
if os.name == 'nt':  # Windows
    # Common installation paths
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Tesseract-OCR\tesseract.exe',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            break


class OCRService:
    """OCR service for extracting text from images"""
    
    def __init__(self):
        self.supported_formats = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif']
    
    def is_tesseract_available(self):
        """Check if Tesseract is properly installed"""
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False
    
    def extract_text(self, image_path):
        """
        Extract text from an image file
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Extracted text as string
        """
        try:
            # Open and process image
            image = Image.open(image_path)
            
            # Convert to RGB if necessary (for PNG with transparency)
            if image.mode in ('RGBA', 'P'):
                image = image.convert('RGB')
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(image, lang='eng')
            
            # Clean up the text
            text = text.strip()
            
            return text if text else "No text could be extracted from the image."
            
        except Exception as e:
            raise OCRError(f"Failed to extract text: {str(e)}")
    
    def extract_text_from_bytes(self, image_bytes):
        """
        Extract text from image bytes (for uploaded files)
        
        Args:
            image_bytes: Image file content as bytes
            
        Returns:
            Extracted text as string
        """
        try:
            from io import BytesIO
            
            # Open image from bytes
            image = Image.open(BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'P'):
                image = image.convert('RGB')
            
            # Extract text
            text = pytesseract.image_to_string(image, lang='eng')
            text = text.strip()
            
            return text if text else "No text could be extracted from the image."
            
        except Exception as e:
            raise OCRError(f"Failed to extract text: {str(e)}")
    
    def extract_and_categorize(self, image_path=None, image_bytes=None):
        """
        Extract text and categorize it
        
        Args:
            image_path: Path to image file (optional)
            image_bytes: Image bytes (optional)
            
        Returns:
            dict with 'text' and 'category'
        """
        if image_bytes:
            text = self.extract_text_from_bytes(image_bytes)
        elif image_path:
            text = self.extract_text(image_path)
        else:
            raise OCRError("No image provided")
        
        category = categorize_text(text) if text else "General"
        
        return {
            'text': text,
            'category': category
        }
    
    def is_valid_format(self, filename):
        """Check if file format is supported"""
        ext = os.path.splitext(filename)[1].lower()
        return ext in self.supported_formats
    
    def get_supported_formats(self):
        """Get list of supported image formats"""
        return self.supported_formats.copy()


class OCRError(Exception):
    """Custom exception for OCR errors"""
    pass


# Create singleton instance
_ocr_service = None

def get_ocr_service():
    """Get or create OCR service singleton"""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = OCRService()
    return _ocr_service


def extract_text_from_image(image_path=None, image_bytes=None):
    """Convenience function to extract text from image"""
    service = get_ocr_service()
    if image_bytes:
        return service.extract_text_from_bytes(image_bytes)
    elif image_path:
        return service.extract_text(image_path)
    raise OCRError("No image provided")


def extract_and_categorize_image(image_path=None, image_bytes=None):
    """Convenience function to extract and categorize text"""
    service = get_ocr_service()
    return service.extract_and_categorize(image_path=image_path, image_bytes=image_bytes)


def check_tesseract():
    """Check if Tesseract is available"""
    service = get_ocr_service()
    return service.is_tesseract_available()
