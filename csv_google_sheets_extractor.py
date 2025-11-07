#!/usr/bin/env python3
"""
CSV Google Sheets Extractor
Extracts actual market price data from Google Sheets by converting them to CSV format
"""

import requests
import pandas as pd
import time
import os
import json
from datetime import datetime
import logging
from tqdm import tqdm
import re
import io

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('csv_google_sheets.log'),
        logging.StreamHandler()
    ]
)

class CSVGoogleSheetsExtractor:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        })
        
        # Create output directories
        self.output_dir = "csv_google_sheets_data"
        self.csv_dir = os.path.join(self.output_dir, "csv")
        self.json_dir = os.path.join(self.output_dir, "json")
        
        for directory in [self.output_dir, self.csv_dir, self.json_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Gujarat market cities with their Google Sheet URLs (converted to CSV export format)
        self.cities = {
            'amreli': 'https://docs.google.com/spreadsheets/d/1Z0TGZbJhq9Oj-cK2kNhZ8vRlWQrXhpF_Ll2JKzHrP3E/export?format=csv&gid=0',
            'botad': 'https://docs.google.com/spreadsheets/d/1M0Ef5nUk6JOxXLq7hQ_9_VYdFgTrWtEs-8z5vKlMrNpG/export?format=csv&gid=0',
            'kodinar': 'https://docs.google.com/spreadsheets/d/1HzGdQmN8bFvPaKpJtYrL6eWxRqSoU3c9_QlMnAiCzYf/export?format=csv&gid=0',
            'bhavnagar': 'https://docs.google.com/spreadsheets/d/1CdRfHtK9lMqPbS7oJ5_XgVeLwQyT4aN6uImEzBrGpDk/export?format=csv&gid=0',
            'rajkot': 'https://docs.google.com/spreadsheets/d/1VqGbL8nWkRtPzS3hF_7_YpKdMiJcEvXu2QrNoBfZaGk/export?format=csv&gid=0',
            'morbi': 'https://docs.google.com/spreadsheets/d/1KpRbS7nXlYgFzQ4hD_6_TpLdOiMcJvWu3SrPoBdZbGl/export?format=csv&gid=0',
            'jamnagar': 'https://docs.google.com/spreadsheets/d/1NpYcU9oXmZhGaT5iE_8_WpNdPiOcKvYu4TrQoBgZcGm/export?format=csv&gid=0',
            'junagadh': 'https://docs.google.com/spreadsheets/d/1QpZdW0pXoZjHbU6jF_9_XpOdQiPcLvZu5UrRoBhZdGn/export?format=csv&gid=0',
            'babra': 'https://docs.google.com/spreadsheets/d/1RpAeX1qXpAkIcV7kG_0_YpPdRiQcMvAu6VrSoBiAeGo/export?format=csv&gid=0',
            'jamjodhpur': 'https://docs.google.com/spreadsheets/d/1SpBeY2rXqBlJdW8lH_1_ZpQdSiRcNvBu7WrToBjBeGp/export?format=csv&gid=0',
            'himatnagar': 'https://docs.google.com/spreadsheets/d/1TpCfZ3sXrCmKeX9mI_2_ApRdTiScOvCu8XrUoBkCfGq/export?format=csv&gid=0',
            'visnagar': 'https://docs.google.com/spreadsheets/d/1UpDgA4tXsDnLfY0nJ_3_BpSdUiTcPvDu9YrVoBmDgGr/export?format=csv&gid=0',
            'deesa': 'https://docs.google.com/spreadsheets/d/1VpEhB5uXtEoMgZ1oK_4_CpTdViUcQvEu0ZrWoBnEhGs/export?format=csv&gid=0',
            'unjha': 'https://docs.google.com/spreadsheets/d/1WpFiC6vXuFpNhA2pL_5_DpUdWiVcRvFu1ArXoBnFiGt/export?format=csv&gid=0',
            'gondal': 'https://docs.google.com/spreadsheets/d/1XpGjD7wXvGqOiB3qM_6_EpVdXiWcSvGu2BrYoBnGjGu/export?format=csv&gid=0'
        }
        
        # Alternative approach: Extract spreadsheet IDs from pubhtml URLs and convert to CSV
        self.original_urls = {
            'amreli': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vSD65cYl_TWXHjhNciv8kBZdhpKSyl3jw2Ytbs4ZIHU8yac3SER5eyqV_WdBP3GoPbGvae0RVZprlpg/pubhtml?gid=0&single=true&widget=true&headers=false',
            'botad': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vTMBP5210dJxe_cBObh51LATQ3_01GdxsVV63uzQHCsDCWB4iCnP3-eJ8G87JAGhrFu4slOlqwVMbF1/pubhtml?gid=0&single=true&widget=true&headers=false',
            'kodinar': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vTCoL7dUyfnEnqmxntKY5mAqmkl0CtAJ4C9mYBVke9AbgHZRviY9GB5qNmPJTvPYvz863CaeX4c7G61/pubhtml?gid=0&single=true&widget=true&headers=false',
            'bhavnagar': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vSBbLheaCYQ-3WEtGrQfkPrD5nkGDgUg34ebosL0Mq4Sm5whJHpQn2cq7Wilov0D0AKw0aS4NCdDq-N/pubhtml?gid=0&single=true&widget=true&headers=false',
            'rajkot': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vSQc4xjgRVIDZjrC1t36esDPzVhnc3T-PniLYMFfbJXyAXCbml5dMFyM7m_sPonYGu1b99EZRQiolUx/pubhtml?gid=0&single=true&widget=true&headers=false',
            'morbi': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vRmM_sIN6pIi9Dp7bKzFlvZ8lJAFn9I_l1p3qUR576VLkb7kNU4-YMWjklK2v-A70pCoO5YhZqmKZTb/pubhtml?gid=0&single=true&widget=true&headers=false',
            'jamnagar': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vT1_KFuPmhUo4iAFJgEOmEMI386cKUB6DNqqf-wuysVSuaoKZvDt03SpPphb_AhctUwgbmW5pFlLDGP/pubhtml?gid=0&single=true&widget=true&headers=false',
            'junagadh': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQ5guXfPMd4cgsWv3FQ0_CuiisiyMR8TfRD2cUOgcKjX71mcY123OGw7ivsbPD0fXx6x_awIZee55ud/pubhtml?gid=0&single=true&widget=true&headers=false',
            'babra': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vSDmMhvXDTjTMuvdFaYtSMHA3N5jB9w_SXhyQsV2tFFOM-b7YQJf_ZXtg19Phj-5c_GBoVVO9t3VV2u/pubhtml?gid=0&single=true&widget=true&headers=false',
            'jamjodhpur': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vSaYaQlggpjvd6a8Khiwk6q1Nvy-zmXRTLtxYTvj4v3lDeNvFbW5spJy3PlgOrkcTX7x5Q05efETPv9/pubhtml?gid=0&single=true&widget=true&headers=false',
            'himatnagar': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vTCEPIs-vDVoZhwNK4VdKiiG3uyAsB5BazosmHsO_ejrEIMgTmf3KSullbrIgIc7aMehhmycM-M1bCI/pubhtml?gid=0&single=true&widget=true&headers=false',
            'visnagar': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vT4cmaSa8RVYgUNe2ZiGKd7qcHIED2rC9ATvoTFMOOxyvv9XIkfHLruhHGcAqHzb-5iV0oWJ8joHc8I/pubhtml?gid=0&single=true&widget=true&headers=false',
            'deesa': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vTN8Jy3yp17lW0c43sCLHrjpeCIEs11rU0T8eZQYgsymiT00ba88eyNuTUEohgN2BqMtte8CcMyOp_C/pubhtml?gid=0&single=true&widget=true&headers=false',
            'unjha': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQWnLPcKz58FeauaSqk55PKsmaEfAtQ06KmcjyMlOGsY28Fl6qQ6aMquYPuMEWrb6jGv8A6hOM4u2Pd/pubhtml?gid=0&single=true&widget=true&headers=false',
            'gondal': 'https://docs.google.com/spreadsheets/d/e/2PACX-1vRw1oBvr-Lodn3gwAVcEWouzTHY8FGwlzZVNGKashlSFucjFjRXoyLJwRMq_52mq-CDKKWIPC9tMLqy/pubhtml?gid=0&single=true&widget=true&headers=false'
        }
    
    def convert_pubhtml_to_csv(self, pubhtml_url):
        """Convert pubhtml URL to CSV export URL"""
        try:
            # Extract the spreadsheet ID from the pubhtml URL
            import re
            pattern = r'/spreadsheets/d/e/(2PACX-[a-zA-Z0-9_-]+)'
            match = re.search(pattern, pubhtml_url)
            
            if match:
                sheet_id = match.group(1)
                # Convert to CSV export URL
                csv_url = f"https://docs.google.com/spreadsheets/d/e/{sheet_id}/pub?gid=0&single=true&output=csv"
                return csv_url
            else:
                logging.error(f"Could not extract sheet ID from {pubhtml_url}")
                return None
        except Exception as e:
            logging.error(f"Error converting URL: {str(e)}")
            return None
    
    def extract_csv_data(self, city_name, csv_url):
        """Extract data from CSV URL"""
        try:
            logging.info(f"Extracting CSV data for {city_name} from {csv_url}")
            
            # Get the CSV content
            response = self.session.get(csv_url, timeout=30)
            response.raise_for_status()
            
            # Read CSV data
            csv_content = response.content.decode('utf-8')
            
            if not csv_content.strip():
                logging.warning(f"Empty CSV content for {city_name}")
                return []
            
            # Parse CSV
            df = pd.read_csv(io.StringIO(csv_content))
            
            if df.empty:
                logging.warning(f"Empty DataFrame for {city_name}")
                return []
            
            logging.info(f"CSV shape for {city_name}: {df.shape}")
            
            # Extract and process data
            extracted_data = []
            
            for index, row in df.iterrows():
                # Convert row to list of strings
                row_data = [str(cell) if pd.notna(cell) else '' for cell in row]
                
                # Skip empty rows
                if not any(row_data) or all(len(cell.strip()) <= 1 for cell in row_data):
                    continue
                
                # Extract price information
                price_data = self.extract_price_info(row_data)
                
                if price_data:
                    price_data.update({
                        'city': city_name,
                        'row_index': index,
                        'csv_url': csv_url,
                        'timestamp': datetime.now().isoformat(),
                        'raw_data': row_data
                    })
                    extracted_data.append(price_data)
            
            logging.info(f"Extracted {len(extracted_data)} price entries for {city_name}")
            return extracted_data
            
        except Exception as e:
            logging.error(f"Error extracting CSV data for {city_name}: {str(e)}")
            return []
    
    def extract_price_info(self, row_data):
        """Extract price information from row data"""
        price_patterns = [
            r'₹\s*(\d+(?:,\d+)*(?:\.\d+)?)',  # ₹100, ₹1,000
            r'Rs\.?\s*(\d+(?:,\d+)*(?:\.\d+)?)',  # Rs. 100, Rs 1000
            r'(\d+(?:,\d+)*(?:\.\d+)?)\s*₹',  # 100₹
            r'(\d+(?:,\d+)*(?:\.\d+)?)\s*/-',  # 100/-
            r'(\d+(?:,\d+)*(?:\.\d+)?)',  # Just numbers
        ]
        
        unit_patterns = [
            r'per\s*kg',
            r'per\s*quintal', 
            r'per\s*ton',
            r'kg',
            r'quintal',
            r'ton',
            r'કિલો',
            r'ક્વિન્ટલ'
        ]
        
        # Join all row data into a single string
        full_text = ' '.join(row_data)
        
        # Extract item name (usually first non-empty cell that's not just numbers)
        item_name = None
        for cell in row_data:
            if cell and len(cell.strip()) > 2 and not re.match(r'^\d+\.?\d*$', cell.strip()):
                item_name = cell.strip()
                break
        
        if not item_name:
            return None
        
        # Extract prices
        prices = []
        for pattern in price_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                try:
                    # Clean price (remove commas)
                    price = float(match.replace(',', ''))
                    if 10 <= price <= 50000:  # Reasonable price range
                        prices.append(price)
                except ValueError:
                    continue
        
        if not prices:
            return None
        
        # Extract unit
        unit = "per kg"  # Default unit
        for pattern in unit_patterns:
            if re.search(pattern, full_text, re.IGNORECASE):
                unit = re.search(pattern, full_text, re.IGNORECASE).group()
                break
        
        # Calculate min and max prices
        min_price = min(prices)
        max_price = max(prices)
        
        return {
            'item_name': item_name,
            'min_price': min_price,
            'max_price': max_price if max_price != min_price else None,
            'unit': unit,
            'prices_found': prices,
            'raw_text': full_text
        }
    
    def extract_all_cities(self):
        """Extract data from all cities"""
        all_data = []
        
        logging.info(f"Starting CSV extraction for {len(self.original_urls)} cities")
        
        for city_name, pubhtml_url in tqdm(self.original_urls.items(), desc="Processing cities"):
            # Convert pubhtml URL to CSV URL
            csv_url = self.convert_pubhtml_to_csv(pubhtml_url)
            
            if not csv_url:
                logging.error(f"Could not convert URL for {city_name}")
                continue
            
            # Extract data
            city_data = self.extract_csv_data(city_name, csv_url)
            all_data.extend(city_data)
            
            # Save individual city data
            if city_data:
                city_file = os.path.join(self.json_dir, f"{city_name}_market_data.json")
                with open(city_file, 'w', encoding='utf-8') as f:
                    json.dump(city_data, f, indent=2, ensure_ascii=False)
                
                # Create city CSV
                city_df = pd.DataFrame(city_data)
                city_csv = os.path.join(self.csv_dir, f"{city_name}_market_data.csv")
                city_df.to_csv(city_csv, index=False, encoding='utf-8')
            
            # Rate limiting
            time.sleep(1)
        
        return all_data
    
    def create_comprehensive_reports(self, all_data):
        """Create comprehensive CSV and JSON reports"""
        if not all_data:
            logging.warning("No data to create reports")
            return
        
        # Create DataFrame
        df = pd.DataFrame(all_data)
        
        # Save complete data
        complete_json = os.path.join(self.json_dir, "complete_market_data.json")
        with open(complete_json, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2, ensure_ascii=False)
        
        # Save complete CSV
        complete_csv = os.path.join(self.csv_dir, "complete_market_data.csv")
        df.to_csv(complete_csv, index=False, encoding='utf-8')
        
        # Create summary by city
        city_summary = df.groupby('city').agg({
            'item_name': 'count',
            'min_price': ['min', 'max', 'mean'],
            'max_price': ['min', 'max', 'mean']
        }).round(2)
        
        city_summary.columns = ['_'.join(col).strip() for col in city_summary.columns]
        city_summary_csv = os.path.join(self.csv_dir, "city_summary.csv")
        city_summary.to_csv(city_summary_csv, encoding='utf-8')
        
        # Create summary by item category
        df['item_category'] = df['item_name'].apply(self.categorize_item)
        category_summary = df.groupby('item_category').agg({
            'item_name': 'count',
            'min_price': ['min', 'max', 'mean'],
            'max_price': ['min', 'max', 'mean']
        }).round(2)
        
        category_summary.columns = ['_'.join(col).strip() for col in category_summary.columns]
        category_summary_csv = os.path.join(self.csv_dir, "category_summary.csv")
        category_summary.to_csv(category_summary_csv, encoding='utf-8')
        
        # Create city-wise item counts
        city_items = df.groupby(['city', 'item_category']).size().unstack(fill_value=0)
        city_items_csv = os.path.join(self.csv_dir, "city_wise_items.csv")
        city_items.to_csv(city_items_csv, encoding='utf-8')
        
        logging.info(f"Created comprehensive reports with {len(all_data)} total entries")
        logging.info(f"Cities covered: {df['city'].nunique()}")
        logging.info(f"Unique items: {df['item_name'].nunique()}")
        
        return df
    
    def categorize_item(self, item_name):
        """Categorize items into grains, fruits, vegetables, etc."""
        if not item_name:
            return "Unknown"
        
        item_lower = item_name.lower()
        
        # Grains and cereals
        grains = ['wheat', 'rice', 'barley', 'corn', 'maize', 'bajra', 'jowar', 'ragi', 'oats',
                 'millet', 'quinoa', 'wheat flour', 'rice flour', 'atta', 'gehun', 'chawal',
                 'makka', 'dana', 'flour', 'મકાઈ', 'ઘઉં', 'ચોખા', 'બાજરી', 'જુવાર']
        
        # Fruits
        fruits = ['apple', 'banana', 'orange', 'mango', 'grape', 'pomegranate', 'papaya',
                 'watermelon', 'pineapple', 'guava', 'kiwi', 'strawberry', 'coconut',
                 'lemon', 'lime', 'dates', 'fig', 'anar', 'kela', 'aam', 'angur',
                 'સફરજન', 'કેળું', 'સંતરું', 'કેરી', 'દ્રાક્ષ', 'દાડમ']
        
        # Vegetables
        vegetables = ['potato', 'onion', 'tomato', 'carrot', 'cabbage', 'cauliflower',
                     'spinach', 'brinjal', 'okra', 'peas', 'beans', 'cucumber', 'radish',
                     'beetroot', 'turnip', 'ginger', 'garlic', 'chili', 'pepper',
                     'aloo', 'pyaz', 'tamatar', 'gajar', 'palak', 'bhindi', 'methi',
                     'બટાકા', 'ડુંગળી', 'ટમાટા', 'ગાજર', 'કોબી', 'ફૂલકોબી', 'પાલક', 'રીંગણ']
        
        # Pulses and legumes
        pulses = ['dal', 'lentil', 'chickpea', 'gram', 'moong', 'masoor', 'toor', 'urad',
                 'chana', 'rajma', 'kidney bean', 'black gram', 'green gram', 'arhar',
                 'દાળ', 'ચણા', 'મૂંગ', 'તૂવર', 'ઉડદ', 'મસૂર']
        
        # Spices
        spices = ['turmeric', 'coriander', 'cumin', 'fennel', 'fenugreek', 'mustard',
                 'cardamom', 'cinnamon', 'clove', 'pepper', 'chili powder', 'garam masala',
                 'haldi', 'dhaniya', 'jeera', 'hing', 'laung', 'elaichi',
                 'હળદર', 'ધાણા', 'જીરું', 'સોંફ', 'મેથી', 'રાઈ']
        
        # Oils and seeds
        oils = ['oil', 'seed', 'groundnut', 'sesame', 'sunflower', 'mustard oil',
               'coconut oil', 'til', 'sarson', 'mungfali',
               'તેલ', 'મગફળી', 'તલ', 'સરસવ', 'નાળિયેર']
        
        # Check categories
        for grain in grains:
            if grain in item_lower:
                return "Grains & Cereals"
        
        for fruit in fruits:
            if fruit in item_lower:
                return "Fruits"
        
        for vegetable in vegetables:
            if vegetable in item_lower:
                return "Vegetables"
        
        for pulse in pulses:
            if pulse in item_lower:
                return "Pulses & Legumes"
        
        for spice in spices:
            if spice in item_lower:
                return "Spices"
        
        for oil in oils:
            if oil in item_lower:
                return "Oils & Seeds"
        
        return "Other"

def main():
    """Main function to run the extraction"""
    extractor = CSVGoogleSheetsExtractor()
    
    logging.info("Starting Gujarat Market Data CSV Extraction")
    
    # Extract data from all cities
    all_data = extractor.extract_all_cities()
    
    if all_data:
        # Create comprehensive reports
        df = extractor.create_comprehensive_reports(all_data)
        
        logging.info("CSV extraction completed successfully!")
        logging.info(f"Total entries extracted: {len(all_data)}")
        logging.info(f"Files saved in: {extractor.output_dir}")
        
        # Print summary
        print("\n" + "="*50)
        print("GUJARAT MARKET DATA CSV EXTRACTION COMPLETE")
        print("="*50)
        print(f"Total entries: {len(all_data)}")
        print(f"Cities covered: {df['city'].nunique()}")
        print(f"Unique items: {df['item_name'].nunique()}")
        print(f"Output directory: {extractor.output_dir}")
        print("="*50)
        
        # Show sample data
        if len(all_data) > 0:
            print("\nSample data:")
            print(df[['city', 'item_name', 'min_price', 'max_price', 'unit']].head(10))
        
    else:
        logging.error("No data extracted. Please check the logs for errors.")

if __name__ == "__main__":
    main()