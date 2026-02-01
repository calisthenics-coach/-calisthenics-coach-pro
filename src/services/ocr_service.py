"""
Calisthenics Coach Pro - OCR Service
EasyOCR integration for mess menu text extraction and processing
"""

import streamlit as st
import easyocr
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from typing import List, Dict, Tuple, Optional
import re
from dataclasses import dataclass
import logging

@dataclass
class OCRResult:
    """OCR extraction result"""
    text: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    
@dataclass
class MenuItem:
    """Extracted menu item"""
    name: str
    category: str = "unknown"
    confidence: float = 0.0
    original_text: str = ""

class OCRService:
    """OCR service for mess menu text extraction"""
    
    def __init__(self):
        self.reader = None
        self.supported_languages = ['en', 'hi']  # English and Hindi
        self.initialize_reader()
    
    @st.cache_resource
    def initialize_reader(_self):
        """Initialize EasyOCR reader with caching"""
        try:
            reader = easyocr.Reader(['en', 'hi'], gpu=False)
            return reader
        except Exception as e:
            st.error(f"Failed to initialize OCR reader: {str(e)}")
            return None
    
    def preprocess_image(self, image: Image.Image) -> np.ndarray:
        """Preprocess image for better OCR accuracy"""
        # Convert PIL to OpenCV format
        img_array = np.array(image)
        
        # Convert to grayscale if needed
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # Apply image enhancements
        # 1. Increase contrast
        enhanced = cv2.convertScaleAbs(gray, alpha=1.2, beta=10)
        
        # 2. Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(enhanced, (1, 1), 0)
        
        # 3. Apply adaptive threshold for better text detection
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # 4. Morphological operations to clean up
        kernel = np.ones((1, 1), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def extract_text(self, image: Image.Image) -> List[OCRResult]:
        """Extract text from image using EasyOCR"""
        if not self.reader:
            self.reader = self.initialize_reader()
            if not self.reader:
                return []
        
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image)
            
            # Perform OCR
            results = self.reader.readtext(processed_img)
            
            # Convert to OCRResult objects
            ocr_results = []
            for bbox, text, confidence in results:
                # Convert bbox format
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                x1, y1 = min(x_coords), min(y_coords)
                x2, y2 = max(x_coords), max(y_coords)
                
                ocr_results.append(OCRResult(
                    text=text.strip(),
                    confidence=confidence,
                    bbox=(int(x1), int(y1), int(x2), int(y2))
                ))
            
            return ocr_results
            
        except Exception as e:
            st.error(f"OCR extraction failed: {str(e)}")
            return []
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', text.strip())
        
        # Remove special characters but keep essential ones
        cleaned = re.sub(r'[^\w\s\-\(\)\&\.]', '', cleaned)
        
        # Fix common OCR errors
        replacements = {
            '0': 'O',  # Zero to O in food names
            '1': 'I',  # One to I in food names
            '5': 'S',  # Five to S in some cases
            '@': 'a',  # @ to a
            '8': 'B',  # 8 to B in some cases
        }
        
        for old, new in replacements.items():
            # Only replace if it's likely a food name context
            if any(word in cleaned.lower() for word in ['rice', 'dal', 'curry', 'roti', 'sabzi']):
                cleaned = cleaned.replace(old, new)
        
        return cleaned
    
    def extract_menu_items(self, ocr_results: List[OCRResult]) -> List[MenuItem]:
        """Extract and categorize menu items from OCR results"""
        menu_items = []
        
        # Common Indian food patterns
        food_patterns = {
            'rice': r'\b(?:rice|biryani|pulao|fried\s*rice)\b',
            'dal': r'\b(?:dal|daal|lentil|sambar|rasam)\b',
            'roti': r'\b(?:roti|chapati|naan|paratha|bread)\b',
            'curry': r'\b(?:curry|sabzi|gravy|masala)\b',
            'snacks': r'\b(?:samosa|pakora|vada|chat|chaat|bhel)\b',
            'sweets': r'\b(?:gulab|laddu|halwa|kheer|payasam)\b',
            'beverages': r'\b(?:tea|coffee|juice|lassi|buttermilk)\b',
            'protein': r'\b(?:chicken|mutton|fish|egg|paneer)\b'
        }
        
        for result in ocr_results:
            if result.confidence < 0.3:  # Skip low confidence results
                continue
            
            cleaned_text = self.clean_text(result.text)
            
            # Skip very short text (likely noise)
            if len(cleaned_text) < 3:
                continue
            
            # Categorize the item
            category = "unknown"
            for cat, pattern in food_patterns.items():
                if re.search(pattern, cleaned_text, re.IGNORECASE):
                    category = cat
                    break
            
            # Check if it looks like a food item
            if self.is_likely_food_item(cleaned_text):
                menu_items.append(MenuItem(
                    name=cleaned_text,
                    category=category,
                    confidence=result.confidence,
                    original_text=result.text
                ))
        
        return menu_items
    
    def is_likely_food_item(self, text: str) -> bool:
        """Determine if text is likely a food item"""
        # Skip if too short or too long
        if len(text) < 3 or len(text) > 50:
            return False
        
        # Skip if contains too many numbers
        if sum(c.isdigit() for c in text) > len(text) * 0.3:
            return False
        
        # Skip common non-food words
        non_food_words = {
            'menu', 'today', 'tomorrow', 'breakfast', 'lunch', 'dinner',
            'time', 'price', 'cost', 'rupees', 'rs', 'available', 'fresh',
            'hot', 'cold', 'special', 'combo', 'offer', 'discount'
        }
        
        if text.lower() in non_food_words:
            return False
        
        # Common food indicators
        food_indicators = [
            'rice', 'dal', 'curry', 'roti', 'sabzi', 'chicken', 'mutton',
            'fish', 'egg', 'paneer', 'samosa', 'dosa', 'idli', 'vada',
            'biryani', 'pulao', 'masala', 'fry', 'roast', 'gravy'
        ]
        
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in food_indicators)
    
    def correct_ocr_errors(self, menu_items: List[MenuItem]) -> List[MenuItem]:
        """Apply manual corrections for common OCR errors in Indian food names"""
        corrections = {
            # Common OCR mistakes in Indian food names
            'dal': ['daal', 'dal', 'dhaal'],
            'rice': ['nce', 'nce', 'nse'],
            'roti': ['rot1', 'r0ti', 'rotl'],
            'chicken': ['ch1cken', 'ch1eken', 'chlcken'],
            'biryani': ['b1ryani', 'biryam', 'b1ryanl'],
            'sambar': ['sambar', 'sambhar', 'samber'],
            'rasam': ['rasam', 'rasam', 'rasem'],
            'curry': ['eurry', 'eurry', 'eurry'],
            'masala': ['masa1a', 'masa1a', 'masaIa'],
            'paneer': ['paneer', 'panear', 'paneer']
        }
        
        corrected_items = []
        for item in menu_items:
            corrected_name = item.name
            
            for correct_word, variations in corrections.items():
                for variation in variations:
                    if variation.lower() in corrected_name.lower():
                        corrected_name = corrected_name.lower().replace(variation.lower(), correct_word)
                        break
            
            corrected_items.append(MenuItem(
                name=corrected_name.title(),
                category=item.category,
                confidence=item.confidence,
                original_text=item.original_text
            ))
        
        return corrected_items
    
    def process_menu_image(self, image: Image.Image) -> Dict:
        """Complete pipeline to process menu image"""
        try:
            # Extract text using OCR
            ocr_results = self.extract_text(image)
            
            if not ocr_results:
                return {
                    'success': False,
                    'error': 'No text detected in image',
                    'menu_items': [],
                    'raw_text': []
                }
            
            # Extract menu items
            menu_items = self.extract_menu_items(ocr_results)
            
            # Apply corrections
            corrected_items = self.correct_ocr_errors(menu_items)
            
            # Get raw text for manual correction
            raw_text = [result.text for result in ocr_results if result.confidence > 0.3]
            
            return {
                'success': True,
                'menu_items': corrected_items,
                'raw_text': raw_text,
                'total_items_detected': len(corrected_items),
                'confidence_scores': [item.confidence for item in corrected_items]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'menu_items': [],
                'raw_text': []
            }

# Global OCR service instance
ocr_service = OCRService()