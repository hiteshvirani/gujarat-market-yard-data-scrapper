# Gujarat Market Data Scraper

A single-script solution to extract real-time agricultural commodity prices from Gujarat Bajarbhav website. Extracts data from all 15 major Gujarat market yards and outputs clean JSON data.

## 🎯 Project Overview

Extracts market price data for:
- **250+ price records** across **80+ unique products**
- **15 major Gujarat cities** (Rajkot, Amreli, Gondal, etc.)
- **7 agricultural categories** (grains, pulses, oilseeds, cotton, spices, vegetables, fruits)
- **Complete price ranges** with min/max values and units

## 📦 Features

- ✅ **Direct Google Sheets Access**: Extracts actual tabular data from embedded sheets
- ✅ **Gujarati Text Processing**: Handles native language commodity names
- ✅ **Smart Categorization**: Automatically classifies items into agricultural categories
- ✅ **Data Validation**: Comprehensive cleaning and quality checks
- ✅ **Single JSON Output**: Clean, structured JSON file ready to use
- ✅ **Production Ready**: Robust error handling and logging

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Script
```bash
python3 get_market_data.py
```

### 3. Output
The script generates `market_data.json` with all extracted and cleaned market data.

## 📁 Project Structure

```
gujarat_market_scraper_final/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── get_market_data.py     # Main extraction script (single file)
└── market_data.json       # Output JSON file (generated)
```

## 🏙️ Supported Cities

The scraper covers all 15 major Gujarat market yards:

1. **Amreli** - APMC Market Yard
2. **Rajkot** - APMC Marketing Yard  
3. **Gondal** - Market Yard
4. **Jamjodhpur** - Market Yard
5. **Jamnagar** - APMC Market Yard
6. **Junagadh** - Market Yard
7. **Visnagar** - Market Yard
8. **Botad** - Marketing Yard
9. **Kodinar** - Marketing Yard
10. **Morbi** - Marketing Yard
11. **Bhavnagar** - Marketing Yard
12. **Deesa** - Market Yard
13. **Himatnagar** - Market Yard
14. **Babra** - Market Yard
15. **Unjha** - Market Yard

## 📊 Data Categories

### 🌾 Grains & Cereals
- **Wheat (ઘઉં)**: Multiple varieties including લોકવન, ટુકડા
- **Millet (બાજરો/બાજરી)**: Different grades
- **Sorghum (જુવાર)**: White and regular varieties
- **Peanut varieties (સીંગદાણા)**: Various sizes

### 🫘 Pulses & Legumes  
- **Chickpea (ચણા)**: White, regular, processed varieties
- **Pigeon Pea (તુવેર/તૂવેર)**: Multiple grades
- **Black Gram (અડદ/ઉડદ)**: Various processing stages
- **Groundnut (મગફળી)**: Different number grades

### 🌰 Oilseeds
- **Sesame (તલ)**: White, black, red, Kashmiri varieties
- **Groundnut Oil Seeds**: Multiple grades

### 🧶 Cotton & Fiber
- **Cotton (કપાસ)**: New, old, medium, BT varieties
- **Cotton Seeds (શિંગ)**: Different sizes and qualities

### 🌶️ Spices
- **Cumin (જીરું)**, **Coriander (ધાણા)**, **Ajwain (અજમો)**

### 🥬 Vegetables
- **Onions (ડુંગળી)**: Various varieties including Nashik

## 💻 Usage Example

```python
from get_market_data import GujaratMarketDataExtractor

# Initialize extractor
extractor = GujaratMarketDataExtractor()

# Run extraction and save to JSON
extractor.run('market_data.json')
```

## 📈 Output Format

The JSON file contains an array of objects with the following structure:

```json
[
  {
    "item_name": "કપાસ",
    "min_price": 715.0,
    "max_price": 1672.0,
    "unit": "per kg",
    "prices_found": "[715.0, 1672.0]",
    "raw_text": " કપાસ 715 1672",
    "city": "amreli",
    "row_index": 7,
    "csv_url": "https://...",
    "timestamp": "2025-11-07T11:46:30.411553",
    "raw_data": "['', 'કપાસ', '715', '1672']",
    "category": "Cotton & Fiber"
  }
]
```

## 🔧 Technical Details

### Data Source
- **Primary**: Google Sheets embedded in Gujarat Bajarbhav website
- **Method**: Direct CSV export from public Google Sheets
- **Update Frequency**: Real-time (data updates as sheets are updated)

### Data Processing Pipeline
1. **URL Discovery**: Identify Google Sheet URLs for each city
2. **CSV Extraction**: Convert public sheets to CSV format
3. **Text Processing**: Handle Gujarati text and price patterns
4. **Data Cleaning**: Remove noise, validate prices, categorize items
5. **JSON Output**: Generate clean, structured JSON file

### Price Data Validation
- ✅ Price range validation (₹10 - ₹15,000)
- ✅ Duplicate removal
- ✅ Noise filtering (dates, notes, headers)
- ✅ Category validation
- ✅ City data verification

## ⚙️ Configuration

### Rate Limiting
- 1-second delay between requests
- Respectful scraping practices
- Built-in retry mechanisms

### Error Handling
- Graceful failure recovery
- Comprehensive logging
- Data validation at multiple stages

## 🔍 Data Quality

### Validation Checks
- ✅ Price range validation (₹10 - ₹15,000)
- ✅ Duplicate removal
- ✅ Noise filtering (dates, notes, headers)
- ✅ Category validation
- ✅ City data verification

### Quality Metrics
- **Completeness**: 100% city coverage (15/15)
- **Accuracy**: Manual verification of sample data
- **Consistency**: Standardized formats across all outputs
- **Freshness**: Real-time data from source

## 📜 License

This project is for educational and research purposes. Please respect the source website's terms of service and use the data responsibly.

---

**The Gujarat Market Data Scraper provides comprehensive, real-time agricultural commodity price data from all major market yards across Gujarat state, ready for production use in agricultural analysis, business intelligence, and market research applications.**
