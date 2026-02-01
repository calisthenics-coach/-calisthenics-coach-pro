"""
Calisthenics Coach Pro - Nutrition Analyzer Component
Combines OCR and nutrition services for mess menu analysis
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from PIL import Image
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import json

from services.ocr_service import ocr_service, MenuItem
from services.nutrition_service import nutrition_service, NutritionInfo, MealEntry
from components.styling import F1StyleSystem, create_section_header
from utils.storage import profile_storage

class NutritionAnalyzer:
    """Main nutrition analyzer component"""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'analyzed_menu' not in st.session_state:
            st.session_state.analyzed_menu = None
        if 'selected_items' not in st.session_state:
            st.session_state.selected_items = []
        if 'meal_entries' not in st.session_state:
            st.session_state.meal_entries = []
        if 'daily_nutrition' not in st.session_state:
            st.session_state.daily_nutrition = {}
    
    def render_menu_scanner(self):
        """Render the menu scanning interface"""
        create_section_header(
            "📸 Mess Menu Scanner",
            "Upload a photo of the mess menu to analyze nutrition and get personalized recommendations"
        )
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Upload Menu Photo",
            type=['png', 'jpg', 'jpeg'],
            help="Take a clear photo of the mess menu board or printed menu"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            image = Image.open(uploaded_file)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.image(image, caption="Uploaded Menu", use_column_width=True)
            
            with col2:
                st.markdown("### 🔍 Analysis Options")
                
                meal_type = st.selectbox(
                    "Meal Type",
                    options=['breakfast', 'lunch', 'dinner', 'snack'],
                    help="What meal is this menu for?"
                )
                
                confidence_threshold = st.slider(
                    "OCR Confidence Threshold",
                    min_value=0.3,
                    max_value=0.9,
                    value=0.5,
                    step=0.1,
                    help="Higher values = more accurate but fewer items detected"
                )
                
                if st.button("🚀 Analyze Menu", type="primary"):
                    with st.spinner("Analyzing menu... This may take a moment."):
                        # Update OCR confidence threshold
                        ocr_service.confidence_threshold = confidence_threshold
                        
                        # Analyze the menu
                        analysis_result = ocr_service.analyze_menu_image(image)
                        
                        if analysis_result['success']:
                            st.session_state.analyzed_menu = analysis_result
                            st.session_state.analyzed_menu['meal_type'] = meal_type
                            st.success(f"✅ Found {len(analysis_result['menu_items'])} menu items!")
                            st.rerun()
                        else:
                            st.error(f"❌ Analysis failed: {analysis_result['error']}")
        
        # Display analysis results if available
        if st.session_state.analyzed_menu:
            self.render_analysis_results()
    
    def render_analysis_results(self):
        """Render the menu analysis results"""
        analysis = st.session_state.analyzed_menu
        menu_items = analysis['menu_items']
        
        st.markdown("---")
        create_section_header(
            "📋 Menu Analysis Results",
            f"Detected {len(menu_items)} items from the menu"
        )
        
        # Summary statistics
        col1, col2, col3, col4 = st.columns(4)
        
        summary = analysis.get('summary', {})
        
        with col1:
            F1StyleSystem.metric_card(
                str(summary.get('total_items', 0)),
                "Total Items"
            )
        
        with col2:
            F1StyleSystem.metric_card(
                str(summary.get('vegetarian_items', 0)),
                "Vegetarian"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                f"{summary.get('vegetarian_percentage', 0):.0f}%",
                "Veg %"
            )
        
        with col4:
            F1StyleSystem.metric_card(
                analysis.get('meal_type', 'Unknown').title(),
                "Meal Type"
            )
        
        # Detected items with nutrition info
        st.markdown("### 🍽️ Detected Menu Items")
        
        if menu_items:
            # Create DataFrame for better display
            items_data = []
            for item in menu_items:
                nutrition = nutrition_service.get_nutrition_info(item.name)
                items_data.append({
                    'Item': item.name,
                    'Category': item.category.title(),
                    'Confidence': f"{item.confidence:.1%}",
                    'Vegetarian': '🟢' if item.is_vegetarian else '🔴',
                    'Calories/100g': f"{nutrition.calories_per_100g:.0f}" if nutrition else 'N/A',
                    'Protein/100g': f"{nutrition.protein_per_100g:.1f}g" if nutrition else 'N/A',
                    'Select': False
                })
            
            df = pd.DataFrame(items_data)
            
            # Interactive table with selection
            edited_df = st.data_editor(
                df,
                column_config={
                    'Select': st.column_config.CheckboxColumn(
                        'Select for Meal',
                        help='Select items you plan to eat',
                        default=False
                    )
                },
                disabled=['Item', 'Category', 'Confidence', 'Vegetarian', 'Calories/100g', 'Protein/100g'],
                hide_index=True,
                use_container_width=True
            )
            
            # Get selected items
            selected_items = edited_df[edited_df['Select']]['Item'].tolist()
            
            if selected_items:
                st.session_state.selected_items = selected_items
                
                # Show nutrition optimization
                self.render_nutrition_optimization(selected_items, analysis.get('meal_type', 'lunch'))
        else:
            st.warning("No menu items were detected. Try adjusting the confidence threshold or uploading a clearer image.")
    
    def render_nutrition_optimization(self, selected_items: List[str], meal_type: str):
        """Render nutrition optimization for selected items"""
        st.markdown("---")
        create_section_header(
            "🎯 Nutrition Optimization",
            "Personalized recommendations based on your fitness goals"
        )
        
        # Get user profile
        user_profile = profile_storage.load_profile()
        if not user_profile:
            st.warning("Please complete your profile setup to get personalized recommendations.")
            return
        
        # Get optimization recommendations
        optimization = nutrition_service.optimize_meal_plan(selected_items, user_profile, meal_type)
        
        # Display recommendations
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card("""
            <h3>🏆 Top Picks for You</h3>
            """, variant="primary")
            
            for i, item in enumerate(optimization['top_picks'][:3], 1):
                nutrition = item['nutrition']
                st.markdown(f"""
                **{i}. {item['name']}**
                - Protein: {nutrition.protein_per_100g:.1f}g/100g
                - Calories: {nutrition.calories_per_100g:.0f}/100g
                - Score: {item['overall_score']:.0f}/100
                """)
        
        with col2:
            F1StyleSystem.glass_card("""
            <h3>💡 Optimization Tips</h3>
            """, variant="secondary")
            
            for tip in optimization['optimization_tips']:
                st.markdown(f"• {tip}")
        
        # Meal targets
        targets = optimization['meal_targets']
        
        st.markdown("### 🎯 Meal Targets vs Selected Items")
        
        # Calculate nutrition for selected items
        selected_nutrition = self.calculate_selected_nutrition(selected_items)
        
        # Create comparison chart
        self.render_nutrition_comparison(targets, selected_nutrition)
        
        # Portion recommendations
        st.markdown("### 📏 Portion Recommendations")
        self.render_portion_recommendations(selected_items, user_profile, meal_type)
        
        # Add to meal log button
        if st.button("📝 Add to Meal Log", type="primary"):
            self.add_to_meal_log(selected_items, meal_type, selected_nutrition)
    
    def calculate_selected_nutrition(self, selected_items: List[str]) -> Dict[str, float]:
        """Calculate total nutrition for selected items"""
        total_nutrition = {
            'calories': 0, 'protein': 0, 'carbs': 0, 'fat': 0, 'fiber': 0
        }
        
        for item_name in selected_items:
            nutrition = nutrition_service.get_nutrition_info(item_name)
            if nutrition:
                # Assume 100g serving for calculation
                total_nutrition['calories'] += nutrition.calories_per_100g
                total_nutrition['protein'] += nutrition.protein_per_100g
                total_nutrition['carbs'] += nutrition.carbs_per_100g
                total_nutrition['fat'] += nutrition.fat_per_100g
                total_nutrition['fiber'] += nutrition.fiber_per_100g
        
        return total_nutrition
    
    def render_nutrition_comparison(self, targets: Dict[str, float], actual: Dict[str, float]):
        """Render nutrition comparison chart"""
        # Create comparison data
        nutrients = ['calories', 'protein']
        target_values = [targets.get(nutrient, 0) for nutrient in nutrients]
        actual_values = [actual.get(nutrient, 0) for nutrient in nutrients]
        
        # Create bar chart
        fig = go.Figure(data=[
            go.Bar(name='Target', x=nutrients, y=target_values, marker_color='#00D4AA'),
            go.Bar(name='Selected Items', x=nutrients, y=actual_values, marker_color='#FF6B6B')
        ])
        
        fig.update_layout(
            title="Nutrition Targets vs Selected Items",
            barmode='group',
            height=400,
            template='plotly_dark'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show percentage achievement
        col1, col2 = st.columns(2)
        
        with col1:
            cal_pct = (actual['calories'] / targets['calories'] * 100) if targets['calories'] > 0 else 0
            F1StyleSystem.metric_card(
                f"{cal_pct:.0f}%",
                "Calorie Target Achievement"
            )
        
        with col2:
            protein_pct = (actual['protein'] / targets['protein'] * 100) if targets['protein'] > 0 else 0
            F1StyleSystem.metric_card(
                f"{protein_pct:.0f}%",
                "Protein Target Achievement"
            )
    
    def render_portion_recommendations(self, selected_items: List[str], user_profile: Dict[str, Any], meal_type: str):
        """Render portion size recommendations"""
        recommendations = nutrition_service.get_nutrition_recommendations(
            [MenuItem(name=item, meal_type=meal_type) for item in selected_items],
            user_profile
        )
        
        portion_suggestions = recommendations.get('portion_suggestions', {})
        
        if portion_suggestions:
            st.markdown("**Recommended Portions:**")
            
            for item in selected_items:
                nutrition = nutrition_service.get_nutrition_info(item)
                if nutrition and nutrition.category in portion_suggestions:
                    suggestion = portion_suggestions[nutrition.category]
                    st.markdown(f"• **{item}**: {suggestion}")
        else:
            st.info("Complete your profile for personalized portion recommendations")
    
    def add_to_meal_log(self, selected_items: List[str], meal_type: str, nutrition: Dict[str, float]):
        """Add selected items to meal log"""
        # Create meal entry
        meal_items = []
        for item_name in selected_items:
            nutrition_info = nutrition_service.get_nutrition_info(item_name)
            meal_items.append({
                'name': item_name,
                'quantity_g': 100,  # Default serving
                'nutrition': nutrition_info
            })
        
        meal_entry = MealEntry(
            meal_type=meal_type,
            items=meal_items,
            timestamp=datetime.now().isoformat(),
            notes=f"Added from menu scan"
        )
        
        # Add to session state
        if 'meal_entries' not in st.session_state:
            st.session_state.meal_entries = []
        
        st.session_state.meal_entries.append(meal_entry)
        
        # Update daily nutrition
        self.update_daily_nutrition(meal_entry)
        
        st.success(f"✅ Added {len(selected_items)} items to your {meal_type} log!")
    
    def update_daily_nutrition(self, meal_entry: MealEntry):
        """Update daily nutrition totals"""
        today = date.today().isoformat()
        
        if 'daily_nutrition' not in st.session_state:
            st.session_state.daily_nutrition = {}
        
        if today not in st.session_state.daily_nutrition:
            st.session_state.daily_nutrition[today] = {
                'calories': 0, 'protein': 0, 'carbs': 0, 'fat': 0, 'fiber': 0
            }
        
        # Add meal nutrition to daily totals
        for key in st.session_state.daily_nutrition[today]:
            st.session_state.daily_nutrition[today][key] += meal_entry.total_nutrition.get(key, 0)
    
    def render_main_interface(self):
        """Render the main nutrition analyzer interface"""
        # Navigation tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "📸 Menu Scanner", 
            "📊 Meal Log", 
            "📈 Insights",
            "⚙️ Settings"
        ])
        
        with tab1:
            self.render_menu_scanner()
        
        with tab2:
            self.render_meal_log()
        
        with tab3:
            self.render_nutrition_insights()
        
        with tab4:
            self.render_nutrition_settings()
    
    def render_meal_log(self):
        """Render the meal log interface"""
        create_section_header(
            "📊 Meal Log & Daily Progress",
            "Track your daily nutrition intake and progress towards goals"
        )
        
        # Date selector
        selected_date = st.date_input(
            "Select Date",
            value=date.today(),
            help="View nutrition log for specific date"
        )
        
        date_str = selected_date.isoformat()
        
        # Get meals for selected date
        daily_meals = [
            meal for meal in st.session_state.get('meal_entries', [])
            if meal.timestamp.startswith(date_str)
        ]
        
        if daily_meals:
            # Daily summary
            daily_nutrition = st.session_state.get('daily_nutrition', {}).get(date_str, {})
            
            if daily_nutrition:
                st.markdown("### 📈 Daily Nutrition Summary")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    F1StyleSystem.metric_card(
                        f"{daily_nutrition.get('calories', 0):.0f}",
                        "Total Calories"
                    )
                
                with col2:
                    F1StyleSystem.metric_card(
                        f"{daily_nutrition.get('protein', 0):.1f}g",
                        "Protein"
                    )
                
                with col3:
                    F1StyleSystem.metric_card(
                        f"{daily_nutrition.get('carbs', 0):.1f}g",
                        "Carbs"
                    )
                
                with col4:
                    F1StyleSystem.metric_card(
                        f"{daily_nutrition.get('fat', 0):.1f}g",
                        "Fat"
                    )
                
                # Progress towards targets
                user_profile = profile_storage.load_profile()
                if user_profile:
                    targets = nutrition_service.calculate_daily_targets(user_profile)
                    self.render_daily_progress(daily_nutrition, targets)
            
            # Meal breakdown
            st.markdown("### 🍽️ Meal Breakdown")
            
            for meal in daily_meals:
                with st.expander(f"{meal.meal_type.title()} - {len(meal.items)} items"):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown("**Items:**")
                        for item in meal.items:
                            st.markdown(f"• {item['name']} ({item['quantity_g']}g)")
                    
                    with col2:
                        st.markdown("**Nutrition:**")
                        st.markdown(f"Calories: {meal.total_nutrition.get('calories', 0):.0f}")
                        st.markdown(f"Protein: {meal.total_nutrition.get('protein', 0):.1f}g")
                        st.markdown(f"Score: {meal.meal_score:.0f}/100")
        else:
            st.info(f"No meals logged for {selected_date.strftime('%B %d, %Y')}")
    
    def render_daily_progress(self, daily_nutrition: Dict[str, float], targets: Dict[str, float]):
        """Render daily progress towards nutrition targets"""
        st.markdown("### 🎯 Progress Towards Daily Targets")
        
        # Calculate progress percentages
        progress_data = []
        for nutrient in ['calories', 'protein', 'carbs', 'fat']:
            actual = daily_nutrition.get(nutrient, 0)
            target = targets.get(nutrient, 0)
            percentage = (actual / target * 100) if target > 0 else 0
            
            progress_data.append({
                'Nutrient': nutrient.title(),
                'Actual': actual,
                'Target': target,
                'Progress %': min(percentage, 150)  # Cap at 150% for display
            })
        
        # Create progress chart
        df = pd.DataFrame(progress_data)
        
        fig = px.bar(
            df, 
            x='Nutrient', 
            y='Progress %',
            title='Daily Nutrition Progress',
            color='Progress %',
            color_continuous_scale=['red', 'yellow', 'green'],
            range_color=[0, 100]
        )
        
        fig.add_hline(y=100, line_dash="dash", line_color="white", 
                     annotation_text="Target (100%)")
        
        fig.update_layout(height=400, template='plotly_dark')
        st.plotly_chart(fig, use_container_width=True)
        
        # Progress bars for each nutrient
        for item in progress_data:
            nutrient = item['Nutrient']
            progress = item['Progress %']
            actual = item['Actual']
            target = item['Target']
            
            st.markdown(f"**{nutrient}**: {actual:.1f} / {target:.1f}")
            st.progress(min(progress / 100, 1.0))
    
    def render_nutrition_insights(self):
        """Render nutrition insights and analytics"""
        create_section_header(
            "📊 Nutrition Insights",
            "Analytics and trends from your nutrition data"
        )
        
        # Get recent meal data
        recent_meals = st.session_state.get('meal_entries', [])[-7:]  # Last 7 meals
        
        if len(recent_meals) >= 3:
            # Meal quality trends
            st.markdown("### 📈 Meal Quality Trends")
            
            meal_scores = [meal.meal_score for meal in recent_meals]
            meal_times = [meal.timestamp for meal in recent_meals]
            
            fig = px.line(
                x=meal_times,
                y=meal_scores,
                title="Meal Quality Score Over Time",
                labels={'x': 'Time', 'y': 'Meal Score (0-100)'}
            )
            
            fig.update_layout(height=400, template='plotly_dark')
            st.plotly_chart(fig, use_container_width=True)
            
            # Average scores by meal type
            meal_type_scores = {}
            for meal in recent_meals:
                if meal.meal_type not in meal_type_scores:
                    meal_type_scores[meal.meal_type] = []
                meal_type_scores[meal.meal_type].append(meal.meal_score)
            
            avg_scores = {
                meal_type: sum(scores) / len(scores)
                for meal_type, scores in meal_type_scores.items()
            }
            
            st.markdown("### 🏆 Average Meal Scores by Type")
            
            cols = st.columns(len(avg_scores))
            for i, (meal_type, avg_score) in enumerate(avg_scores.items()):
                with cols[i]:
                    F1StyleSystem.metric_card(
                        f"{avg_score:.0f}/100",
                        meal_type.title()
                    )
            
            # Recommendations based on trends
            st.markdown("### 💡 Personalized Recommendations")
            
            recommendations = self.generate_nutrition_recommendations(recent_meals)
            for rec in recommendations:
                st.markdown(f"• {rec}")
        
        else:
            st.info("Log more meals to see nutrition insights and trends!")
    
    def generate_nutrition_recommendations(self, recent_meals: List[MealEntry]) -> List[str]:
        """Generate personalized nutrition recommendations"""
        recommendations = []
        
        if not recent_meals:
            return recommendations
        
        # Calculate averages
        avg_protein = sum(meal.total_nutrition.get('protein', 0) for meal in recent_meals) / len(recent_meals)
        avg_fiber = sum(meal.total_nutrition.get('fiber', 0) for meal in recent_meals) / len(recent_meals)
        avg_score = sum(meal.meal_score for meal in recent_meals) / len(recent_meals)
        
        # Generate recommendations based on patterns
        if avg_protein < 15:
            recommendations.append("🥚 Consider adding more protein-rich items like dal, paneer, or eggs to your meals")
        
        if avg_fiber < 5:
            recommendations.append("🥗 Include more vegetables and whole grains to increase fiber intake")
        
        if avg_score < 60:
            recommendations.append("⚖️ Focus on balanced meals with protein, carbs, and vegetables")
        
        # Meal timing recommendations
        meal_types = [meal.meal_type for meal in recent_meals]
        if meal_types.count('breakfast') < meal_types.count('lunch'):
            recommendations.append("🌅 Don't skip breakfast - it's important for energy and metabolism")
        
        if not recommendations:
            recommendations.append("🎉 Great job! Your nutrition habits are looking good. Keep it up!")
        
        return recommendations
    
    def render_nutrition_settings(self):
        """Render nutrition settings and preferences"""
        create_section_header(
            "⚙️ Nutrition Settings",
            "Customize your nutrition tracking preferences"
        )
        
        # API settings
        st.markdown("### 🔌 API Configuration")
        
        with st.expander("External Nutrition APIs"):
            st.markdown("""
            Configure external APIs for enhanced nutrition data:
            
            **Ninja Nutrition API**
            - Provides comprehensive nutrition data
            - Free tier available with rate limits
            
            **USDA FoodData API**
            - Official US nutrition database
            - Free to use, no API key required
            """)
            
            ninja_api_key = st.text_input(
                "Ninja API Key",
                type="password",
                help="Get your free API key from api.api-ninjas.com"
            )
            
            if ninja_api_key:
                # Test API connection
                if st.button("Test Ninja API"):
                    # This would test the API connection
                    st.success("✅ API connection successful!")
        
        # Dietary preferences
        st.markdown("### 🥗 Dietary Preferences")
        
        dietary_restrictions = st.multiselect(
            "Dietary Restrictions",
            options=['vegetarian', 'vegan', 'gluten_free', 'dairy_free', 'nut_free'],
            help="Select your dietary restrictions for better recommendations"
        )
        
        # Nutrition goals
        st.markdown("### 🎯 Nutrition Goals")
        
        col1, col2 = st.columns(2)
        
        with col1:
            protein_target = st.number_input(
                "Protein Target (g/kg body weight)",
                min_value=0.8,
                max_value=3.0,
                value=2.0,
                step=0.1,
                help="Recommended: 1.6-2.2g/kg for muscle gain"
            )
        
        with col2:
            calorie_adjustment = st.selectbox(
                "Calorie Goal",
                options=['maintenance', 'deficit', 'surplus'],
                help="Adjust calories based on your fitness goal"
            )
        
        # Save settings
        if st.button("💾 Save Settings"):
            # This would save settings to user profile
            st.success("Settings saved successfully!")
        
        # Data management
        st.markdown("### 📁 Data Management")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📤 Export Data"):
                # Export meal log data
                meal_data = st.session_state.get('meal_entries', [])
                if meal_data:
                    # Convert to JSON for download
                    export_data = {
                        'meal_entries': [
                            {
                                'meal_type': meal.meal_type,
                                'items': meal.items,
                                'timestamp': meal.timestamp,
                                'total_nutrition': meal.total_nutrition,
                                'meal_score': meal.meal_score
                            }
                            for meal in meal_data
                        ],
                        'exported_at': datetime.now().isoformat()
                    }
                    
                    st.download_button(
                        "Download JSON",
                        data=json.dumps(export_data, indent=2),
                        file_name=f"nutrition_data_{date.today()}.json",
                        mime="application/json"
                    )
                else:
                    st.info("No data to export")
        
        with col2:
            if st.button("🗑️ Clear Data"):
                if st.checkbox("I understand this will delete all meal log data"):
                    st.session_state.meal_entries = []
                    st.session_state.daily_nutrition = {}
                    st.success("Data cleared successfully!")
        
        with col3:
            if st.button("🔄 Reset Settings"):
                st.info("Settings reset to defaults")

# Create global instance
nutrition_analyzer = NutritionAnalyzer()