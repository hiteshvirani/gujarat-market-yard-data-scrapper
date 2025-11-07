#!/usr/bin/env python3
"""
Gujarat Market Data Extractor
Single script to extract, clean, and output market data as JSON
"""

import requests
import pandas as pd
import time
import json
from datetime import datetime
import logging
from tqdm import tqdm
import re
import io

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class GujaratMarketDataExtractor:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        })
        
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
            pattern = r'/spreadsheets/d/e/(2PACX-[a-zA-Z0-9_-]+)'
            match = re.search(pattern, pubhtml_url)
            
            if match:
                sheet_id = match.group(1)
                csv_url = f"https://docs.google.com/spreadsheets/d/e/{sheet_id}/pub?gid=0&single=true&output=csv"
                return csv_url
            else:
                logging.error(f"Could not extract sheet ID from {pubhtml_url}")
                return None
        except Exception as e:
            logging.error(f"Error converting URL: {str(e)}")
            return None
    
    def extract_price_info(self, row_data):
        """Extract price information from row data"""
        price_patterns = [
            r'₹\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'Rs\.?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'(\d+(?:,\d+)*(?:\.\d+)?)\s*₹',
            r'(\d+(?:,\d+)*(?:\.\d+)?)\s*/-',
            r'(\d+(?:,\d+)*(?:\.\d+)?)',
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
        
        full_text = ' '.join(row_data)
        
        item_name = None
        for cell in row_data:
            if cell and len(cell.strip()) > 2 and not re.match(r'^\d+\.?\d*$', cell.strip()):
                item_name = cell.strip()
                break
        
        if not item_name:
            return None
        
        prices = []
        for pattern in price_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                try:
                    price = float(match.replace(',', ''))
                    if 10 <= price <= 50000:
                        prices.append(price)
                except ValueError:
                    continue
        
        if not prices:
            return None
        
        unit = "per kg"
        for pattern in unit_patterns:
            if re.search(pattern, full_text, re.IGNORECASE):
                unit = re.search(pattern, full_text, re.IGNORECASE).group()
                break
        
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
    
    def extract_csv_data(self, city_name, csv_url):
        """Extract data from CSV URL"""
        try:
            logging.info(f"Extracting data for {city_name}...")
            
            response = self.session.get(csv_url, timeout=30)
            response.raise_for_status()
            
            csv_content = response.content.decode('utf-8')
            
            if not csv_content.strip():
                logging.warning(f"Empty CSV content for {city_name}")
                return []
            
            df = pd.read_csv(io.StringIO(csv_content))
            
            if df.empty:
                logging.warning(f"Empty DataFrame for {city_name}")
                return []
            
            extracted_data = []
            
            for index, row in df.iterrows():
                row_data = [str(cell) if pd.notna(cell) else '' for cell in row]
                
                if not any(row_data) or all(len(cell.strip()) <= 1 for cell in row_data):
                    continue
                
                price_data = self.extract_price_info(row_data)
                
                if price_data:
                    price_data.update({
                        'city': city_name,
                        'row_index': int(index),
                        'csv_url': csv_url,
                        'timestamp': datetime.now().isoformat(),
                        'raw_data': str(row_data)
                    })
                    extracted_data.append(price_data)
            
            logging.info(f"Extracted {len(extracted_data)} entries for {city_name}")
            return extracted_data
            
        except Exception as e:
            logging.error(f"Error extracting data for {city_name}: {str(e)}")
            return []
    
    def enhanced_categorize_item(self, item_name):
        """Enhanced categorization with better Gujarati support"""
        if not item_name:
            return "Unknown"
        
        item_lower = str(item_name).lower()
        
        grains_gujarati = ['ઘઉં', 'ઘઉ', 'બાજરો', 'બાજરી', 'જુવાર', 'મકાઈ', 'ચોખા', 'ચાવલ']
        grains_english = ['wheat', 'rice', 'barley', 'corn', 'maize', 'bajra', 'jowar', 'millet', 'oats']
        grains_mixed = ['ટુકડા', 'લોકવન', 'દાણા']
        
        pulses_gujarati = ['ચણા', 'તુવેર', 'તૂવેર', 'અડદ', 'ઉડદ', 'મગ', 'મૂગ', 'મસૂર', 'દાળ']
        pulses_english = ['gram', 'chana', 'toor', 'tuar', 'urad', 'moong', 'mung', 'masoor', 'dal', 'lentil']
        
        oilseeds_gujarati = ['તલ', 'મગફળી', 'સરસવ', 'અળસી', 'સૂર્યમુખી']
        oilseeds_english = ['sesame', 'groundnut', 'peanut', 'mustard', 'sunflower', 'til']
        
        cotton_gujarati = ['કપાસ', 'શિંગ']
        
        spices_gujarati = ['ધાણા', 'જીરું', 'હળદર', 'મરચું', 'મિર્ચ', 'મેથી', 'સોંફ', 'અજમો']
        spices_english = ['coriander', 'cumin', 'turmeric', 'chili', 'pepper', 'fenugreek', 'fennel']
        
        vegetables_gujarati = ['બટાકા', 'ડુંગળી', 'ટમાટું', 'મરચું', 'કોબી', 'ફૂલકોબી']
        vegetables_english = ['potato', 'onion', 'tomato', 'cabbage', 'cauliflower']
        
        fruits_gujarati = ['કેળું', 'સફરજન', 'દ્રાક્ષ', 'કેરી', 'લીંબુ']
        fruits_english = ['banana', 'apple', 'grapes', 'mango', 'lemon']
        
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
    
    def clean_data(self, all_data):
        """Clean and filter the extracted data"""
        logging.info("Cleaning data...")
        
        if not all_data:
            return []
        
        df = pd.DataFrame(all_data)
        
        noise_patterns = [
            r'તારીખ:',
            r'નોંધ:',
            r'રજા',
            r'વેબસાઈટ',
            r'\d+kg',
            r'^\d{1,2}-\d{1,2}-\d{4}',
            r'સુધી',
            r'ભાવ$',
            r'^(ઉંચો|નીચો)',
        ]
        
        valid_items = df['item_name'].copy()
        for pattern in noise_patterns:
            valid_items = valid_items[~valid_items.str.contains(pattern, na=False, regex=True)]
        
        clean_df = df[df['item_name'].isin(valid_items)].copy()
        
        clean_df = clean_df[
            (clean_df['min_price'] >= 10) & 
            (clean_df['min_price'] <= 10000) &
            (clean_df['max_price'].isna() | (clean_df['max_price'] <= 15000))
        ]
        
        clean_df = clean_df[~clean_df['item_name'].str.contains(r'^(પાકનું|નામ|ભાવ)', na=False, regex=True)]
        
        clean_df['category'] = clean_df['item_name'].apply(self.enhanced_categorize_item)
        
        logging.info(f"Cleaned data: {len(clean_df)} records from {len(df)} original records")
        
        return clean_df.to_dict('records')
    
    def extract_all_cities(self):
        """Extract data from all cities"""
        all_data = []
        
        logging.info(f"Starting extraction for {len(self.original_urls)} cities")
        
        for city_name, pubhtml_url in tqdm(self.original_urls.items(), desc="Processing cities"):
            csv_url = self.convert_pubhtml_to_csv(pubhtml_url)
            
            if not csv_url:
                logging.error(f"Could not convert URL for {city_name}")
                continue
            
            city_data = self.extract_csv_data(city_name, csv_url)
            all_data.extend(city_data)
            
            time.sleep(1)
        
        return all_data
    
    def format_output_json(self, clean_data):
        """Format data for JSON output matching the expected format"""
        formatted_data = []
        
        for item in clean_data:
            formatted_item = {
                "item_name": item['item_name'],
                "min_price": float(item['min_price']),
                "max_price": float(item['max_price']) if item['max_price'] is not None else None,
                "unit": item['unit'],
                "prices_found": str(item['prices_found']),
                "raw_text": item['raw_text'],
                "city": item['city'],
                "row_index": int(item['row_index']),
                "csv_url": item['csv_url'],
                "timestamp": item['timestamp'],
                "raw_data": item['raw_data'],
                "category": item['category']
            }
            formatted_data.append(formatted_item)
        
        return formatted_data
    
    def run(self, output_file='market_data.json'):
        """Main execution method"""
        logging.info("Starting Gujarat Market Data Extraction")
        
        all_data = self.extract_all_cities()
        
        if not all_data:
            logging.error("No data extracted!")
            return False
        
        clean_data = self.clean_data(all_data)
        
        if not clean_data:
            logging.error("No clean data after processing!")
            return False
        
        formatted_data = self.format_output_json(clean_data)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(formatted_data, f, indent=2, ensure_ascii=False)
        
        logging.info(f"✅ Successfully saved {len(formatted_data)} records to {output_file}")
        logging.info(f"📊 Cities covered: {len(set(item['city'] for item in formatted_data))}")
        logging.info(f"📦 Categories: {len(set(item['category'] for item in formatted_data))}")
        
        return True

def main():
    extractor = GujaratMarketDataExtractor()
    success = extractor.run('market_data.json')
    
    if success:
        print("\n" + "="*60)
        print("✅ MARKET DATA EXTRACTION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("📁 Output file: market_data.json")
        print("="*60)
    else:
        print("\n❌ Extraction failed. Please check the logs for errors.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())

