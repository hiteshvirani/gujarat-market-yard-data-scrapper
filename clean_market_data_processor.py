#!/usr/bin/env python3
"""
Clean Market Data Processor
Processes and cleans the extracted market data to create proper reports
"""

import pandas as pd
import json
import os
import re
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class CleanMarketDataProcessor:
    def __init__(self):
        self.input_dir = "csv_google_sheets_data"
        self.output_dir = "clean_market_reports"
        self.csv_dir = os.path.join(self.output_dir, "csv")
        self.json_dir = os.path.join(self.output_dir, "json")
        
        for directory in [self.output_dir, self.csv_dir, self.json_dir]:
            os.makedirs(directory, exist_ok=True)
    
    def load_data(self):
        """Load the complete market data"""
        csv_file = os.path.join(self.input_dir, "csv", "complete_market_data.csv")
        if not os.path.exists(csv_file):
            raise FileNotFoundError(f"Data file not found: {csv_file}")
        
        df = pd.read_csv(csv_file)
        logging.info(f"Loaded {len(df)} records from {csv_file}")
        return df
    
    def clean_data(self, df):
        """Clean and filter the data"""
        logging.info("Cleaning data...")
        
        # Filter out invalid/noise entries
        # Remove entries with dates, notes, or other non-product items
        noise_patterns = [
            r'તારીખ:',  # Date
            r'નોંધ:',   # Note
            r'રજા',     # Holiday
            r'વેબસાઈટ', # Website
            r'\d+kg',   # Weight indicators
            r'^\d{1,2}-\d{1,2}-\d{4}', # Date patterns
            r'સુધી',    # Until
            r'ભાવ$',    # Price (standalone)
            r'^(ઉંચો|નીચો)',  # High/Low
        ]
        
        # Create filter condition
        valid_items = df['item_name'].copy()
        for pattern in noise_patterns:
            valid_items = valid_items[~valid_items.str.contains(pattern, na=False, regex=True)]
        
        # Filter original dataframe
        clean_df = df[df['item_name'].isin(valid_items)].copy()
        
        # Additional filters
        # Remove items with unrealistic prices (too high or too low for reasonable market prices)
        clean_df = clean_df[
            (clean_df['min_price'] >= 10) & 
            (clean_df['min_price'] <= 10000) &
            (clean_df['max_price'].isna() | (clean_df['max_price'] <= 15000))
        ]
        
        # Remove items that are likely headers or categories
        clean_df = clean_df[~clean_df['item_name'].str.contains(r'^(પાકનું|નામ|ભાવ)', na=False, regex=True)]
        
        logging.info(f"Cleaned data: {len(clean_df)} records remaining from {len(df)} original records")
        return clean_df
    
    def enhanced_categorize_item(self, item_name):
        """Enhanced categorization with better Gujarati support"""
        if not item_name:
            return "Unknown"
        
        item_lower = str(item_name).lower()
        
        # Grains and cereals (અનાજ)
        grains_gujarati = ['ઘઉં', 'ઘઉ', 'બાજરો', 'બાજરી', 'જુવાર', 'મકાઈ', 'ચોખા', 'ચાવલ']
        grains_english = ['wheat', 'rice', 'barley', 'corn', 'maize', 'bajra', 'jowar', 'millet', 'oats']
        grains_mixed = ['ટુકડા', 'લોકવન', 'દાણા'] # wheat pieces, varieties
        
        # Pulses and legumes (દાળ)
        pulses_gujarati = ['ચણા', 'તુવેર', 'તૂવેર', 'અડદ', 'ઉડદ', 'મગ', 'મૂગ', 'મસૂર', 'દાળ']
        pulses_english = ['gram', 'chana', 'toor', 'tuar', 'urad', 'moong', 'mung', 'masoor', 'dal', 'lentil']
        pulses_colors = ['સફેદ', 'કાળા', 'પીળા'] # white, black, yellow varieties
        
        # Oilseeds (તેલીબીયાં)
        oilseeds_gujarati = ['તલ', 'મગફળી', 'સરસવ', 'અળસી', 'સૂર્યમુખી']
        oilseeds_english = ['sesame', 'groundnut', 'peanut', 'mustard', 'sunflower', 'til']
        oilseeds_varieties = ['સફેદ', 'કાળા', 'કાશ્મીરી'] # varieties
        
        # Cotton and fiber crops (કપાસ)
        cotton_gujarati = ['કપાસ', 'શિંગ']
        cotton_varieties = ['નવો', 'જૂનો', 'મઠડી', 'મોટી', 'દાણા', 'ફાડા', 'દેશી']
        
        # Spices (મસાલા)
        spices_gujarati = ['ધાણા', 'જીરું', 'હળદર', 'મરચું', 'મિર્ચ', 'મેથી', 'સોંફ', 'અજમો']
        spices_english = ['coriander', 'cumin', 'turmeric', 'chili', 'pepper', 'fenugreek', 'fennel']
        
        # Vegetables (શાકભાજી)
        vegetables_gujarati = ['બટાકા', 'ડુંગળી', 'ટમાટું', 'મરચું', 'કોબી', 'ફૂલકોબી']
        vegetables_english = ['potato', 'onion', 'tomato', 'cabbage', 'cauliflower']
        
        # Fruits (ફળ)
        fruits_gujarati = ['કેળું', 'સફરજન', 'દ્રાક્ષ', 'કેરી', 'લીંબુ']
        fruits_english = ['banana', 'apple', 'grapes', 'mango', 'lemon']
        
        # Check categories
        all_grains = grains_gujarati + grains_english + grains_mixed
        if any(grain in item_lower for grain in all_grains):
            return "Grains & Cereals"
        
        all_pulses = pulses_gujarati + pulses_english
        if any(pulse in item_lower for pulse in all_pulses):
            return "Pulses & Legumes"
        
        all_oilseeds = oilseeds_gujarati + oilseeds_english
        if any(seed in item_lower for seed in all_oilseeds):
            return "Oilseeds"
        
        all_cotton = cotton_gujarati
        if any(cotton in item_lower for cotton in all_cotton):
            return "Cotton & Fiber"
        
        all_spices = spices_gujarati + spices_english
        if any(spice in item_lower for spice in all_spices):
            return "Spices"
        
        all_vegetables = vegetables_gujarati + vegetables_english
        if any(veg in item_lower for veg in all_vegetables):
            return "Vegetables"
        
        all_fruits = fruits_gujarati + fruits_english
        if any(fruit in item_lower for fruit in all_fruits):
            return "Fruits"
        
        return "Other"
    
    def create_comprehensive_reports(self, clean_df):
        """Create comprehensive cleaned reports"""
        # Add enhanced categories
        clean_df['category'] = clean_df['item_name'].apply(self.enhanced_categorize_item)
        
        # Save complete clean data
        complete_clean_csv = os.path.join(self.csv_dir, "complete_clean_market_data.csv")
        clean_df.to_csv(complete_clean_csv, index=False, encoding='utf-8')
        
        # Save as JSON
        complete_clean_json = os.path.join(self.json_dir, "complete_clean_market_data.json")
        clean_df.to_json(complete_clean_json, orient='records', indent=2, force_ascii=False)
        
        # Category-wise summary
        category_stats = clean_df.groupby('category').agg({
            'item_name': 'count',
            'min_price': ['min', 'max', 'mean'],
            'max_price': ['min', 'max', 'mean'],
            'city': 'nunique'
        }).round(2)
        
        category_stats.columns = ['_'.join(col).strip() for col in category_stats.columns]
        category_stats_csv = os.path.join(self.csv_dir, "category_statistics.csv")
        category_stats.to_csv(category_stats_csv, encoding='utf-8')
        
        # City-wise summary
        city_stats = clean_df.groupby('city').agg({
            'item_name': 'count',
            'category': 'nunique',
            'min_price': ['min', 'max', 'mean'],
            'max_price': ['min', 'max', 'mean']
        }).round(2)
        
        city_stats.columns = ['_'.join(col).strip() for col in city_stats.columns]
        city_stats_csv = os.path.join(self.csv_dir, "city_statistics.csv")
        city_stats.to_csv(city_stats_csv, encoding='utf-8')
        
        # Category-wise city distribution
        category_city_matrix = clean_df.groupby(['category', 'city']).size().unstack(fill_value=0)
        category_city_csv = os.path.join(self.csv_dir, "category_city_matrix.csv")
        category_city_matrix.to_csv(category_city_csv, encoding='utf-8')
        
        # Individual category reports
        for category in clean_df['category'].unique():
            if category != "Other":
                category_data = clean_df[clean_df['category'] == category]
                category_file = os.path.join(self.csv_dir, f"{category.lower().replace(' & ', '_').replace(' ', '_')}_items.csv")
                category_data[['city', 'item_name', 'min_price', 'max_price', 'unit']].to_csv(
                    category_file, index=False, encoding='utf-8'
                )
        
        # Top items by price
        top_expensive = clean_df.nlargest(20, 'min_price')[['city', 'item_name', 'category', 'min_price', 'max_price']]
        top_expensive_csv = os.path.join(self.csv_dir, "top_expensive_items.csv")
        top_expensive.to_csv(top_expensive_csv, index=False, encoding='utf-8')
        
        # City-wise item counts
        city_item_counts = clean_df['city'].value_counts().sort_values(ascending=False)
        city_item_counts_csv = os.path.join(self.csv_dir, "city_item_counts.csv")
        city_item_counts.to_csv(city_item_counts_csv, header=['item_count'], encoding='utf-8')
        
        return clean_df, category_stats, city_stats
    
    def generate_summary_report(self, clean_df, category_stats, city_stats):
        """Generate a summary report"""
        summary = {
            "extraction_timestamp": datetime.now().isoformat(),
            "total_items": len(clean_df),
            "unique_items": clean_df['item_name'].nunique(),
            "cities_covered": clean_df['city'].nunique(),
            "categories_found": clean_df['category'].nunique(),
            "price_range": {
                "minimum": float(clean_df['min_price'].min()),
                "maximum": float(clean_df['max_price'].max()) if clean_df['max_price'].notna().any() else float(clean_df['min_price'].max()),
                "average_min": float(clean_df['min_price'].mean()),
                "average_max": float(clean_df['max_price'].mean()) if clean_df['max_price'].notna().any() else None
            },
            "category_breakdown": category_stats['item_name_count'].to_dict(),
            "city_breakdown": city_stats['item_name_count'].to_dict(),
            "top_cities_by_items": clean_df['city'].value_counts().head(10).to_dict(),
            "categories": list(clean_df['category'].unique())
        }
        
        summary_file = os.path.join(self.json_dir, "market_data_summary.json")
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        return summary
    
    def print_report(self, summary):
        """Print a formatted report"""
        print("\n" + "="*80)
        print("GUJARAT MARKET DATA - COMPREHENSIVE REPORT")
        print("="*80)
        print(f"📊 Total Items Extracted: {summary['total_items']}")
        print(f"🏪 Unique Product Names: {summary['unique_items']}")
        print(f"🏙️  Cities Covered: {summary['cities_covered']}")
        print(f"📂 Categories Found: {summary['categories_found']}")
        print()
        
        print("💰 PRICE RANGE:")
        print(f"   Minimum Price: ₹{summary['price_range']['minimum']:.2f}")
        print(f"   Maximum Price: ₹{summary['price_range']['maximum']:.2f}")
        print(f"   Average Min Price: ₹{summary['price_range']['average_min']:.2f}")
        print()
        
        print("📊 CATEGORY BREAKDOWN:")
        for category, count in sorted(summary['category_breakdown'].items(), key=lambda x: x[1], reverse=True):
            print(f"   {category}: {count} items")
        print()
        
        print("🏙️  TOP CITIES BY ITEM COUNT:")
        for city, count in list(summary['top_cities_by_items'].items())[:10]:
            print(f"   {city.title()}: {count} items")
        print()
        
        print("📂 CATEGORIES AVAILABLE:")
        for category in sorted(summary['categories']):
            print(f"   ✓ {category}")
        print()
        
        print("📁 FILES GENERATED:")
        print("   CSV Reports:")
        print("     - complete_clean_market_data.csv")
        print("     - category_statistics.csv")
        print("     - city_statistics.csv")
        print("     - category_city_matrix.csv")
        print("     - top_expensive_items.csv")
        print("     - Individual category files")
        print()
        print("   JSON Reports:")
        print("     - complete_clean_market_data.json")
        print("     - market_data_summary.json")
        print("="*80)

def main():
    """Main processing function"""
    processor = CleanMarketDataProcessor()
    
    try:
        # Load data
        df = processor.load_data()
        
        # Clean data
        clean_df = processor.clean_data(df)
        
        # Create reports
        clean_df, category_stats, city_stats = processor.create_comprehensive_reports(clean_df)
        
        # Generate summary
        summary = processor.generate_summary_report(clean_df, category_stats, city_stats)
        
        # Print report
        processor.print_report(summary)
        
        logging.info(f"Processing completed successfully! Reports saved in: {processor.output_dir}")
        
    except Exception as e:
        logging.error(f"Error during processing: {str(e)}")
        raise

if __name__ == "__main__":
    main()