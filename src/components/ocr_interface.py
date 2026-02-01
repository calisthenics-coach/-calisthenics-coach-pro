"""
Calisthenics Coach Pro - OCR Interface Components
Photo upload, preview, crop, and manual correction interface
"""

import streamlit as st
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Tuple, Optional
import io
import base64
from src.services.ocr_service import ocr_service, MenuItem
from src.services.nutrition_service import nutrition_service
from src.components.styling import F1StyleSystem

class OCRInterface:
    """OCR interface for mess menu processing"""
    
    def __init__(self):
        self.max_image_size = (1024, 1024)
        self.supported_formats = ['jpg', 'jpeg', 'png', 'bmp']
    
    def render_photo_upload(self) -> Optional[Image.Image]:
        """Render photo upload interface with preview"""
        st.markdown("### 📸 Upload Mess Menu Photo")
        
        # Upload widget
        uploaded_file = st.file_uploader(
            "Choose a mess menu image",
            type=self.supported_formats,
            help="Upload a clear photo of the mess menu board"
        )
        
        if uploaded_file is not None:
            # Load and display image
            image = Image.open(uploaded_file)
            
            # Resize if too large
            if image.size[0] > self.max_image_size[0] or image.size[1] > self.max_image_size[1]:
                image.thumbnail(self.max_image_size, Image.Resampling.LANCZOS)
            
            # Display preview
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.image(image, caption="Uploaded Menu Image", use_column_width=True)
            
            with col2:
                st.markdown("**Image Info:**")
                st.write(f"• Size: {image.size[0]} x {image.size[1]}")
                st.write(f"• Format: {image.format}")
                st.write(f"• Mode: {image.mode}")
                
                # Image enhancement options
                st.markdown("**Enhancement Options:**")
                
                enhance_contrast = st.checkbox("Enhance Contrast", value=True)
                enhance_brightness = st.checkbox("Enhance Brightness", value=False)
                
                if enhance_contrast or enhance_brightness:
                    enhanced_image = self.enhance_image(image, enhance_contrast, enhance_brightness)
                    return enhanced_image
            
            return image
        
        # Show sample images for demo
        st.markdown("**📋 Tips for better OCR results:**")
        tips = [
            "🔆 Ensure good lighting on the menu board",
            "📐 Take photo straight-on (avoid angles)",
            "🔍 Get close enough to read text clearly",
            "📱 Hold phone steady to avoid blur",
            "🌟 Avoid shadows and reflections"
        ]
        
        for tip in tips:
            st.markdown(f"• {tip}")
        
        return None
    
    def enhance_image(self, image: Image.Image, enhance_contrast: bool = True, 
                     enhance_brightness: bool = False) -> Image.Image:
        """Apply image enhancements for better OCR"""
        enhanced = image.copy()
        
        if enhance_contrast:
            from PIL import ImageEnhance
            enhancer = ImageEnhance.Contrast(enhanced)
            enhanced = enhancer.enhance(1.2)
        
        if enhance_brightness:
            from PIL import ImageEnhance
            enhancer = ImageEnhance.Brightness(enhanced)
            enhanced = enhancer.enhance(1.1)
        
        return enhanced
    
    def render_crop_interface(self, image: Image.Image) -> Image.Image:
        """Render image cropping interface"""
        st.markdown("### ✂️ Crop Menu Area (Optional)")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.image(image, caption="Click and drag to select menu area", use_column_width=True)
        
        with col2:
            st.markdown("**Crop Controls:**")
            
            crop_enabled = st.checkbox("Enable Cropping", value=False)
            
            if crop_enabled:
                # Simple crop controls (in a real app, this would be interactive)
                left = st.slider("Left", 0, image.width, 0)
                top = st.slider("Top", 0, image.height, 0)
                right = st.slider("Right", left, image.width, image.width)
                bottom = st.slider("Bottom", top, image.height, image.height)
                
                if st.button("Apply Crop"):
                    cropped = image.crop((left, top, right, bottom))
                    st.success("Image cropped successfully!")
                    return cropped
        
        return image
    
    def render_ocr_processing(self, image: Image.Image) -> Dict:
        """Process image with OCR and show results"""
        st.markdown("### 🔍 OCR Processing")
        
        if st.button("🚀 Extract Menu Items", type="primary"):
            with st.spinner("Processing image with OCR..."):
                # Process image
                result = ocr_service.process_menu_image(image)
                
                if result['success']:
                    st.success(f"✅ Detected {result['total_items_detected']} menu items!")
                    
                    # Show confidence scores
                    if result['confidence_scores']:
                        avg_confidence = sum(result['confidence_scores']) / len(result['confidence_scores'])
                        F1StyleSystem.metric_card(f"{avg_confidence:.1%}", "Average Confidence")
                    
                    return result
                else:
                    st.error(f"❌ OCR failed: {result['error']}")
                    return result
        
        return {'success': False, 'menu_items': [], 'raw_text': []}
    
    def render_manual_correction(self, ocr_result: Dict) -> List[MenuItem]:
        """Render manual correction interface for OCR results"""
        st.markdown("### ✏️ Review & Correct Menu Items")
        
        if not ocr_result['success'] or not ocr_result['menu_items']:
            st.warning("No menu items detected. Try uploading a clearer image.")
            return []
        
        corrected_items = []
        
        # Show detected items for correction
        st.markdown("**Detected Items:** (Edit if needed)")
        
        for i, item in enumerate(ocr_result['menu_items']):
            col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
            
            with col1:
                corrected_name = st.text_input(
                    f"Item {i+1}",
                    value=item.name,
                    key=f"item_name_{i}",
                    label_visibility="collapsed"
                )
            
            with col2:
                category = st.selectbox(
                    "Category",
                    options=['rice', 'dal', 'roti', 'curry', 'protein', 'snacks', 'sweets', 'beverages', 'unknown'],
                    index=['rice', 'dal', 'roti', 'curry', 'protein', 'snacks', 'sweets', 'beverages', 'unknown'].index(item.category),
                    key=f"item_category_{i}",
                    label_visibility="collapsed"
                )
            
            with col3:
                confidence_color = "🟢" if item.confidence > 0.7 else "🟡" if item.confidence > 0.4 else "🔴"
                st.markdown(f"{confidence_color} {item.confidence:.1%}")
            
            with col4:
                include_item = st.checkbox("Include", value=True, key=f"include_{i}", label_visibility="collapsed")
            
            if include_item and corrected_name.strip():
                corrected_items.append(MenuItem(
                    name=corrected_name.strip(),
                    category=category,
                    confidence=item.confidence,
                    original_text=item.original_text
                ))
        
        # Add manual items
        st.markdown("**Add Missing Items:**")
        
        col1, col2, col3 = st.columns([3, 2, 1])
        
        with col1:
            manual_item = st.text_input("Add item manually", placeholder="e.g., Chicken Biryani")
        
        with col2:
            manual_category = st.selectbox(
                "Category",
                options=['rice', 'dal', 'roti', 'curry', 'protein', 'snacks', 'sweets', 'beverages'],
                key="manual_category"
            )
        
        with col3:
            if st.button("➕ Add"):
                if manual_item.strip():
                    corrected_items.append(MenuItem(
                        name=manual_item.strip(),
                        category=manual_category,
                        confidence=1.0,
                        original_text=manual_item
                    ))
                    st.success(f"Added: {manual_item}")
        
        # Show raw OCR text for reference
        if ocr_result['raw_text']:
            with st.expander("🔍 Raw OCR Text (for reference)"):
                for i, text in enumerate(ocr_result['raw_text']):
                    st.code(f"{i+1}. {text}")
        
        return corrected_items
    
    def render_nutrition_analysis(self, menu_items: List[MenuItem]) -> None:
        """Render nutrition analysis for menu items"""
        if not menu_items:
            return
        
        st.markdown("### 🍽️ Nutrition Analysis")
        
        # Let user select items and portions
        selected_items = []
        
        st.markdown("**Select items and portion sizes:**")
        
        for i, item in enumerate(menu_items):
            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
            
            with col1:
                selected = st.checkbox(item.name, key=f"select_{i}")
            
            with col2:
                if selected:
                    portion = st.selectbox(
                        "Portion",
                        options=["Small (100g)", "Medium (150g)", "Large (200g)", "Extra Large (250g)", "Custom"],
                        key=f"portion_{i}",
                        label_visibility="collapsed"
                    )
            
            with col3:
                if selected:
                    if portion == "Custom":
                        custom_size = st.number_input(
                            "Grams",
                            min_value=10,
                            max_value=500,
                            value=150,
                            key=f"custom_{i}",
                            label_visibility="collapsed"
                        )
                        portion_size = custom_size
                    else:
                        portion_sizes = {
                            "Small (100g)": 100,
                            "Medium (150g)": 150,
                            "Large (200g)": 200,
                            "Extra Large (250g)": 250
                        }
                        portion_size = portion_sizes[portion]
            
            with col4:
                if selected:
                    st.markdown(f"**{portion_size}g**")
            
            if selected:
                selected_items.append((item.name, portion_size))
        
        # Analyze selected meal
        if selected_items and st.button("🔬 Analyze Meal", type="primary"):
            with st.spinner("Analyzing nutrition..."):
                analysis = nutrition_service.analyze_meal(selected_items)
                
                # Display results
                self.display_nutrition_results(analysis)
    
    def display_nutrition_results(self, analysis) -> None:
        """Display comprehensive nutrition analysis results"""
        # Macro overview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(f"{analysis.total_calories:.0f}", "Calories")
        with col2:
            F1StyleSystem.metric_card(f"{analysis.total_protein:.1f}g", "Protein")
        with col3:
            F1StyleSystem.metric_card(f"{analysis.total_carbs:.1f}g", "Carbs")
        with col4:
            F1StyleSystem.metric_card(f"{analysis.total_fat:.1f}g", "Fat")
        
        # Macro percentages
        st.markdown("### 📊 Macronutrient Distribution")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            F1StyleSystem.metric_card(f"{analysis.protein_percentage:.1f}%", "Protein %")
        with col2:
            F1StyleSystem.metric_card(f"{analysis.carbs_percentage:.1f}%", "Carbs %")
        with col3:
            F1StyleSystem.metric_card(f"{analysis.fat_percentage:.1f}%", "Fat %")
        
        # Optimization score
        st.markdown("### 🎯 Meal Optimization")
        
        score_color = "🟢" if analysis.optimization_score >= 80 else "🟡" if analysis.optimization_score >= 60 else "🔴"
        F1StyleSystem.metric_card(f"{score_color} {analysis.optimization_score:.0f}/100", "Optimization Score")
        
        # Recommendations
        if analysis.recommendations:
            st.markdown("**💡 Recommendations:**")
            for rec in analysis.recommendations:
                st.markdown(f"• {rec}")
        
        # Detailed breakdown
        with st.expander("📋 Detailed Item Breakdown"):
            for item in analysis.items:
                st.markdown(f"**{item['name']}** ({item['serving_size_g']}g)")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Calories", f"{item['calories']:.0f}")
                with col2:
                    st.metric("Protein", f"{item['protein']:.1f}g")
                with col3:
                    st.metric("Carbs", f"{item['carbs']:.1f}g")
                with col4:
                    st.metric("Fat", f"{item['fat']:.1f}g")
                
                confidence_indicator = "🟢" if item['confidence'] > 0.7 else "🟡" if item['confidence'] > 0.4 else "🔴"
                st.caption(f"{confidence_indicator} Confidence: {item['confidence']:.1%} | Source: {item['source']}")
                st.markdown("---")
        
        # Meal swaps
        current_items = [item['name'] for item in analysis.items]
        swaps = nutrition_service.suggest_meal_swaps(current_items)
        
        if swaps:
            with st.expander("🔄 Suggested Meal Swaps"):
                for swap in swaps:
                    st.markdown(f"**{swap['current']}** → {swap['suggestion']}")
                    st.caption(f"Reason: {swap['reason']}")
    
    def render_complete_interface(self) -> None:
        """Render the complete OCR interface"""
        st.markdown("## 📸 Mess Menu OCR & Nutrition Analysis")
        st.markdown("Upload a photo of your mess menu to get instant nutrition analysis and optimization suggestions.")
        
        # Step 1: Photo Upload
        image = self.render_photo_upload()
        
        if image is not None:
            # Step 2: Optional Cropping
            processed_image = self.render_crop_interface(image)
            
            # Step 3: OCR Processing
            ocr_result = self.render_ocr_processing(processed_image)
            
            if ocr_result['success']:
                # Step 4: Manual Correction
                corrected_items = self.render_manual_correction(ocr_result)
                
                if corrected_items:
                    # Step 5: Nutrition Analysis
                    self.render_nutrition_analysis(corrected_items)
                    
                    # Save to history
                    if st.button("💾 Save Analysis"):
                        from src.utils.storage import profile_storage
                        
                        analysis_data = {
                            'menu_items': [{'name': item.name, 'category': item.category} for item in corrected_items],
                            'image_processed': True,
                            'meal_type': 'mess_menu'
                        }
                        
                        profile_storage.save_nutrition_entry(analysis_data)
                        st.success("Analysis saved to your nutrition history!")

# Global OCR interface instance
ocr_interface = OCRInterface()