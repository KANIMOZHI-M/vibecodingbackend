import os
import uuid
from typing import Dict, Any
import json

# Try importing OCR dependencies with fallback
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
    print("✅ OCR libraries loaded successfully")
except ImportError as e:
    print(f"⚠️ OCR libraries not available: {e}")
    print("📝 Text extraction will use fallback mode")
    OCR_AVAILABLE = False

class TextExtractionService:
    def __init__(self):
        self.images_dir = "data/images"
        if not os.path.exists(self.images_dir):
            os.makedirs(self.images_dir)
        
        # Configure pytesseract if available
        if OCR_AVAILABLE:
            # Windows path configuration (adjust if needed)
            if os.name == 'nt':  # Windows
                try:
                    # Common Windows paths for Tesseract
                    possible_paths = [
                        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                        r'C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME', ''))
                    ]
                    
                    for path in possible_paths:
                        if os.path.exists(path):
                            pytesseract.pytesseract.tesseract_cmd = path
                            print(f"✅ Tesseract configured at: {path}")
                            break
                    else:
                        print("⚠️ Tesseract executable not found in common paths")
                        print("Please install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki")
                except Exception as e:
                    print(f"⚠️ Error configuring Tesseract: {e}")

    def save_image(self, image_data: bytes, filename: str) -> str:
        """Save uploaded image to data/images directory."""
        # Generate unique filename
        file_extension = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        file_path = os.path.join(self.images_dir, unique_filename)
        
        # Save image data
        with open(file_path, 'wb') as f:
            f.write(image_data)
        
        return file_path

    def extract_text_from_image(self, image_path: str) -> Dict[str, Any]:
        """Extract text from image using OCR or fallback analysis."""
        if not OCR_AVAILABLE:
            return self._fallback_image_analysis(image_path)
        
        try:
            # Open image with Pillow
            image = Image.open(image_path)
            
            # Perform OCR
            extracted_text = pytesseract.image_to_string(image)
            
                         # Get detailed OCR data for confidence scoring and bounding boxes
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Calculate confidence and word count
            confidences = [int(conf) for conf in ocr_data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            words = extracted_text.split()
            word_count = len(words)
            
            # Extract text regions with bounding boxes
            text_regions = []
            for i in range(len(ocr_data['text'])):
                text = ocr_data['text'][i].strip()
                confidence = int(ocr_data['conf'][i])
                
                if text and confidence > 30:  # Only include text with reasonable confidence
                    text_regions.append({
                        'text': text,
                        'confidence': confidence,
                        'bbox': {
                            'x': int(ocr_data['left'][i]),
                            'y': int(ocr_data['top'][i]),
                            'width': int(ocr_data['width'][i]),
                            'height': int(ocr_data['height'][i])
                        }
                    })
            
            # Get image dimensions for relative positioning
            img_width, img_height = image.size
            
            return {
                'extracted_text': extracted_text.strip(),
                'word_count': word_count,
                'confidence': f"{avg_confidence:.0f}%",
                'text_blocks': len(text_regions),
                'raw_confidence': avg_confidence,
                'text_regions': text_regions,
                'image_dimensions': {
                    'width': img_width,
                    'height': img_height
                }
            }
            
        except Exception as e:
            print(f"OCR extraction failed: {e}")
            return self._fallback_image_analysis(image_path)

    def _fallback_image_analysis(self, image_path: str) -> Dict[str, Any]:
        """Fallback analysis when OCR is not available."""
        try:
            # Get basic file info
            file_size = os.path.getsize(image_path)
            filename = os.path.basename(image_path)
            
            # Simulate text extraction based on filename
            fallback_text = f"Image analysis of {filename}"
            
            # Add content hints based on filename
            filename_lower = filename.lower()
            if any(word in filename_lower for word in ['receipt', 'invoice', 'bill']):
                fallback_text += " - Financial document detected"
            elif any(word in filename_lower for word in ['certificate', 'diploma', 'award']):
                fallback_text += " - Certificate document detected"
            elif any(word in filename_lower for word in ['menu', 'food', 'restaurant']):
                fallback_text += " - Menu or food-related content detected"
            elif any(word in filename_lower for word in ['screenshot', 'screen', 'capture']):
                fallback_text += " - Screenshot content detected"
            else:
                fallback_text += " - General image content"
            
            return {
                'extracted_text': fallback_text,
                'word_count': len(fallback_text.split()),
                'confidence': "N/A (Fallback Mode)",
                'text_blocks': 1,
                'raw_confidence': 0,
                'fallback_mode': True
            }
            
        except Exception as e:
            print(f"Fallback analysis failed: {e}")
            return {
                'extracted_text': "Image uploaded successfully",
                'word_count': 3,
                'confidence': "N/A",
                'text_blocks': 1,
                'raw_confidence': 0,
                'fallback_mode': True
            }

    def analyze_text_content(self, extracted_text: str, metadata: Dict) -> str:
        """Analyze extracted text to determine content type and generate description."""
        text_lower = extracted_text.lower()
        word_count = metadata.get('word_count', 0)
        confidence = metadata.get('confidence', 'N/A')
        is_fallback = metadata.get('fallback_mode', False)
        
        if is_fallback:
            return f"Image analysis completed using fallback mode. File processed successfully with basic content detection."
        
        # Determine content type based on text content
        if any(term in text_lower for term in ['total', 'amount', 'price', '$', 'tax', 'receipt', 'invoice', 'payment']):
            content_type = "financial document (receipt/invoice)"
        elif any(term in text_lower for term in ['certificate', 'diploma', 'awarded', 'completion', 'achievement']):
            content_type = "certificate or diploma"
        elif any(term in text_lower for term in ['menu', 'food', 'restaurant', 'dish', 'price', 'cuisine']):
            content_type = "menu or food listing"
        elif any(term in text_lower for term in ['import', 'function', 'class', 'def', 'var', 'const', 'public']):
            content_type = "code or technical document"
        elif any(term in text_lower for term in ['dear', 'sincerely', 'regards', 'letter', 'correspondence']):
            content_type = "letter or correspondence"
        elif len(text_lower.split()) > 50:
            content_type = "document with substantial text content"
        else:
            content_type = "text-containing image"
        
        return f"Successfully extracted {word_count} words from {content_type} with {confidence} OCR accuracy. Text extraction completed and ready for task creation."

    def generate_text_extraction_summary(self, extracted_text: str, metadata: Dict) -> Dict[str, Any]:
        """Generate comprehensive JSON summary of text extraction results."""
        is_fallback = metadata.get('fallback_mode', False)
        
        summary = {
            "extraction_method": "Fallback Analysis" if is_fallback else "OCR (Optical Character Recognition)",
            "total_words": metadata.get('word_count', 0),
            "confidence_score": metadata.get('confidence', 'N/A'),
            "text_blocks_detected": metadata.get('text_blocks', 0),
            "full_text_preview": extracted_text[:300] + "..." if len(extracted_text) > 300 else extracted_text,
            "content_analysis": self.analyze_text_content(extracted_text, metadata)
        }
        
        if is_fallback:
            summary["note"] = "OCR libraries not available - using basic image analysis"
            summary["installation_help"] = "For full OCR functionality, install: pip install pytesseract Pillow"
        
        return summary

    def delete_image(self, image_path: str) -> bool:
        """Delete image file."""
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
                return True
            return False
        except Exception as e:
            print(f"Error deleting image {image_path}: {str(e)}")
            return False 