#!/usr/bin/env python3
"""
Run All Gujarat Market Data Extractors
Executes the complete data extraction and processing pipeline
"""

import subprocess
import sys
import os
import time
from datetime import datetime

def run_script(script_name, description):
    """Run a Python script and handle errors"""
    print(f"\n{'='*60}")
    print(f"🚀 {description}")
    print(f"{'='*60}")
    
    try:
        start_time = time.time()
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=False, 
                              text=True, 
                              check=True)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n✅ {description} completed successfully in {duration:.2f} seconds")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ {description} failed with error:")
        print(f"Exit code: {e.returncode}")
        return False
    except Exception as e:
        print(f"\n❌ {description} failed with exception: {str(e)}")
        return False

def main():
    """Main execution function"""
    print(f"""
🌾 GUJARAT MARKET DATA SCRAPER - COMPLETE PIPELINE
=====================================================
Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
=====================================================
    """)
    
    # Check if we're in the right directory
    if not os.path.exists('csv_google_sheets_extractor.py'):
        print("❌ Error: Please run this script from the gujarat_market_scraper_final directory")
        sys.exit(1)
    
    # List of scripts to run in order
    scripts = [
        ('csv_google_sheets_extractor.py', 'Data Extraction from Google Sheets'),
        ('clean_market_data_processor.py', 'Data Cleaning and Processing'),
        ('final_verification_report.py', 'Final Verification and Reporting')
    ]
    
    successful_scripts = []
    failed_scripts = []
    
    overall_start_time = time.time()
    
    # Run each script
    for script, description in scripts:
        if run_script(script, description):
            successful_scripts.append((script, description))
        else:
            failed_scripts.append((script, description))
            
        # Add a small delay between scripts
        time.sleep(1)
    
    overall_end_time = time.time()
    total_duration = overall_end_time - overall_start_time
    
    # Print final summary
    print(f"\n{'='*80}")
    print("📊 PIPELINE EXECUTION SUMMARY")
    print(f"{'='*80}")
    print(f"Total execution time: {total_duration:.2f} seconds")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n✅ Successful scripts ({len(successful_scripts)}):")
    for script, description in successful_scripts:
        print(f"   • {description}")
    
    if failed_scripts:
        print(f"\n❌ Failed scripts ({len(failed_scripts)}):")
        for script, description in failed_scripts:
            print(f"   • {description}")
    
    # Print data location info
    print(f"\n📁 OUTPUT DIRECTORIES:")
    print("   • csv_google_sheets_data/ - Raw extracted data")
    print("   • clean_market_reports/ - Processed and cleaned data")
    
    # Print final status
    if len(successful_scripts) == len(scripts):
        print(f"\n🎉 ALL SCRIPTS COMPLETED SUCCESSFULLY!")
        print("✅ Gujarat Market Data extraction pipeline completed successfully")
        print("🌾 All agricultural commodity data has been extracted and processed")
        
        # Show some key files
        key_files = [
            "clean_market_reports/csv/complete_clean_market_data.csv",
            "clean_market_reports/csv/category_statistics.csv",
            "clean_market_reports/csv/city_statistics.csv"
        ]
        
        print(f"\n📋 KEY OUTPUT FILES:")
        for file_path in key_files:
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ {file_path} ({file_size:,} bytes)")
            else:
                print(f"   ❌ {file_path} (not found)")
        
        return 0
    else:
        print(f"\n⚠️  PIPELINE COMPLETED WITH ERRORS")
        print(f"   {len(successful_scripts)}/{len(scripts)} scripts completed successfully")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)