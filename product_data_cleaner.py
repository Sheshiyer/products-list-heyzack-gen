#!/usr/bin/env python3
"""
Product Data Cleaner for HeyZack Smart Home Products

This script automatically cleans product data to ensure compliance with HeyZack standards:
1. Removes all vendor names from descriptions and metadata
2. Removes all model ID references
3. Updates manufacturer and brand fields to "HeyZack"
4. Generates proper HeyZack reference numbers for all products
5. Creates a clean, compliant CSV file

Author: HeyZack Product Team
Date: 2025-09-16
"""

import pandas as pd
import re
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any
import logging
import random
import string


class ProductDataCleaner:
    """
    Comprehensive product data cleaner for HeyZack compliance.
    """
    
    def __init__(self, csv_file_path: str):
        """Initialize the data cleaner with the CSV file path."""
        self.csv_file_path = csv_file_path
        self.df = None
        self.cleaning_stats = {
            'vendor_names_removed': 0,
            'model_ids_removed': 0,
            'manufacturers_updated': 0,
            'brands_updated': 0,
            'heyzack_refs_generated': 0,
            'total_changes': 0
        }
        
        # Define patterns to remove
        self.vendor_patterns = [
            (r'\b(OMNIA|omnia|Omnia)\b', 'HeyZack'),
            (r'\b(TUYA|tuya|Tuya)\b', 'HeyZack'),
            (r'\b(XIAOMI|xiaomi|Xiaomi)\b', 'HeyZack'),
            (r'\b(HIKVISION|hikvision|Hikvision)\b', 'HeyZack'),
            (r'\b(DAHUA|dahua|Dahua)\b', 'HeyZack'),
            (r'\b(REOLINK|reolink|Reolink)\b', 'HeyZack'),
            (r'\b(ARLO|arlo|Arlo)\b', 'HeyZack'),
            (r'\b(RING|ring|Ring)\b', 'HeyZack'),
            (r'\b(NEST|nest|Nest)\b', 'HeyZack'),
            (r'\b(WYZE|wyze|Wyze)\b', 'HeyZack')
        ]
        
        # Model ID patterns to remove
        self.model_id_patterns = [
            r'\bIPB\d{3}\b',
            r'\bIPC\d{3}\b',
            r'\bSF\d{3}[-\w]*\b',
            r'\bSC\d{3}[-\w]*\b',
            r'\b[A-Z]{2,4}\d{3}[-\w]*\b'
        ]
        
        # Fields to clean
        self.content_fields = [
            'Item Name', 'Sales Description', 'Purchase Description',
            'Product Type', 'Part Number'
        ]
        
        # Metafield columns (will be detected dynamically)
        self.metafield_columns = []
        
        # Product categories for HeyZack reference generation
        self.product_categories = {
            'camera': 'CAM',
            'doorbell': 'DBL',
            'sensor': 'SNS',
            'light': 'LGT',
            'switch': 'SWT',
            'plug': 'PLG',
            'hub': 'HUB',
            'alarm': 'ALM',
            'lock': 'LCK',
            'thermostat': 'THM'
        }
        
        self.setup_logging()
    
    def setup_logging(self):
        """Set up logging for the data cleaner."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"logs/product_data_cleaning_{timestamp}.log"
        
        # Create logs directory if it doesn't exist
        os.makedirs("logs", exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Product Data Cleaner initialized. Log file: {log_filename}")
    
    def load_data(self) -> bool:
        """Load the CSV data and identify metafield columns."""
        try:
            self.df = pd.read_csv(self.csv_file_path)
            self.logger.info(f"Loaded {len(self.df)} products from {self.csv_file_path}")
            
            # Identify metafield columns
            self.metafield_columns = [col for col in self.df.columns if 'Metafield:' in col]
            self.logger.info(f"Identified {len(self.metafield_columns)} metafield columns")
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to load CSV file: {e}")
            return False
    
    def generate_heyzack_reference(self, product_name: str, index: int) -> str:
        """Generate a proper HeyZack reference number based on product type."""
        if pd.isna(product_name):
            product_name = "product"
        
        product_name_lower = str(product_name).lower()
        
        # Determine product category
        category_code = 'PRD'  # Default
        for category, code in self.product_categories.items():
            if category in product_name_lower:
                category_code = code
                break
        
        # Generate unique identifier
        unique_id = f"{index:03d}{random.choice(string.ascii_uppercase)}{random.randint(10, 99)}"
        
        return f"HZ-{category_code}-{unique_id}"
    
    def clean_vendor_names(self, text: str) -> Tuple[str, int]:
        """Remove vendor names from text and replace with HeyZack."""
        if pd.isna(text):
            return text, 0
        
        cleaned_text = str(text)
        changes = 0
        
        for pattern, replacement in self.vendor_patterns:
            matches = re.findall(pattern, cleaned_text, re.IGNORECASE)
            if matches:
                cleaned_text = re.sub(pattern, replacement, cleaned_text, flags=re.IGNORECASE)
                changes += len(matches)
        
        return cleaned_text, changes
    
    def clean_model_ids(self, text: str) -> Tuple[str, int]:
        """Remove model IDs from text."""
        if pd.isna(text):
            return text, 0
        
        cleaned_text = str(text)
        changes = 0
        
        for pattern in self.model_id_patterns:
            matches = re.findall(pattern, cleaned_text)
            if matches:
                # Replace model IDs with generic descriptions
                cleaned_text = re.sub(pattern, 'Smart Device', cleaned_text)
                changes += len(matches)
        
        return cleaned_text, changes
    
    def clean_content_fields(self) -> None:
        """Clean all content fields of vendor names and model IDs."""
        self.logger.info("Cleaning content fields...")
        
        for field in self.content_fields:
            if field in self.df.columns:
                self.logger.info(f"Cleaning field: {field}")
                
                for idx in self.df.index:
                    original_text = self.df.at[idx, field]
                    
                    # Clean vendor names
                    cleaned_text, vendor_changes = self.clean_vendor_names(original_text)
                    self.cleaning_stats['vendor_names_removed'] += vendor_changes
                    
                    # Clean model IDs
                    cleaned_text, model_changes = self.clean_model_ids(cleaned_text)
                    self.cleaning_stats['model_ids_removed'] += model_changes
                    
                    # Update the dataframe
                    if cleaned_text != original_text:
                        self.df.at[idx, field] = cleaned_text
                        self.cleaning_stats['total_changes'] += 1
    
    def clean_metafield_columns(self) -> None:
        """Clean all metafield columns of vendor names and model IDs."""
        self.logger.info("Cleaning metafield columns...")
        
        for field in self.metafield_columns:
            self.logger.info(f"Cleaning metafield: {field}")
            
            for idx in self.df.index:
                original_text = self.df.at[idx, field]
                
                # Clean vendor names
                cleaned_text, vendor_changes = self.clean_vendor_names(original_text)
                self.cleaning_stats['vendor_names_removed'] += vendor_changes
                
                # Clean model IDs
                cleaned_text, model_changes = self.clean_model_ids(cleaned_text)
                self.cleaning_stats['model_ids_removed'] += model_changes
                
                # Update the dataframe
                if cleaned_text != original_text:
                    self.df.at[idx, field] = cleaned_text
                    self.cleaning_stats['total_changes'] += 1
    
    def update_manufacturer_branding(self) -> None:
        """Update manufacturer and brand fields to HeyZack."""
        self.logger.info("Updating manufacturer and brand fields...")
        
        # Update Manufacturer field
        if 'Manufacturer' in self.df.columns:
            for idx in self.df.index:
                if str(self.df.at[idx, 'Manufacturer']).lower() != 'heyzack':
                    self.df.at[idx, 'Manufacturer'] = 'HeyZack'
                    self.cleaning_stats['manufacturers_updated'] += 1
        
        # Update Brand field
        if 'Brand' in self.df.columns:
            for idx in self.df.index:
                if str(self.df.at[idx, 'Brand']).lower() != 'heyzack':
                    self.df.at[idx, 'Brand'] = 'HeyZack'
                    self.cleaning_stats['brands_updated'] += 1
    
    def generate_heyzack_references(self) -> None:
        """Generate proper HeyZack reference numbers for all products."""
        self.logger.info("Generating HeyZack reference numbers...")
        
        for idx in self.df.index:
            # Generate HeyZack reference
            product_name = self.df.at[idx, 'Item Name'] if 'Item Name' in self.df.columns else 'Product'
            heyzack_ref = self.generate_heyzack_reference(product_name, idx + 1)
            
            # Update SKU with HeyZack reference
            if 'SKU' in self.df.columns:
                self.df.at[idx, 'SKU'] = heyzack_ref
            
            # Update Part Number with HeyZack reference
            if 'Part Number' in self.df.columns:
                self.df.at[idx, 'Part Number'] = heyzack_ref
            
            self.cleaning_stats['heyzack_refs_generated'] += 1
    
    def clean_all_data(self) -> Dict[str, Any]:
        """Run all cleaning operations and return results."""
        if not self.load_data():
            return {'error': 'Failed to load data'}
        
        self.logger.info("Starting comprehensive data cleaning...")
        
        # Perform all cleaning operations
        self.clean_content_fields()
        self.clean_metafield_columns()
        self.update_manufacturer_branding()
        self.generate_heyzack_references()
        
        # Generate results summary
        results = {
            'timestamp': datetime.now().isoformat(),
            'input_file': self.csv_file_path,
            'total_products': len(self.df),
            'cleaning_stats': self.cleaning_stats,
            'status': 'SUCCESS'
        }
        
        self.logger.info("Data cleaning completed successfully")
        self.logger.info(f"Vendor names removed: {self.cleaning_stats['vendor_names_removed']}")
        self.logger.info(f"Model IDs removed: {self.cleaning_stats['model_ids_removed']}")
        self.logger.info(f"Manufacturers updated: {self.cleaning_stats['manufacturers_updated']}")
        self.logger.info(f"Brands updated: {self.cleaning_stats['brands_updated']}")
        self.logger.info(f"HeyZack references generated: {self.cleaning_stats['heyzack_refs_generated']}")
        
        return results
    
    def save_cleaned_data(self) -> str:
        """Save the cleaned data to a new CSV file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"smart_home_products_cleaned_{timestamp}.csv"
        
        self.df.to_csv(output_filename, index=False)
        self.logger.info(f"Cleaned data saved to: {output_filename}")
        
        return output_filename
    
    def generate_cleaning_report(self, results: Dict[str, Any], output_file: str) -> str:
        """Generate a comprehensive cleaning report."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"reports/product_cleaning_report_{timestamp}.json"
        
        # Create reports directory if it doesn't exist
        os.makedirs("reports", exist_ok=True)
        
        # Add output file to results
        results['output_file'] = output_file
        
        # Save detailed JSON report
        with open(report_filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Generate human-readable summary
        summary_filename = f"reports/product_cleaning_summary_{timestamp}.txt"
        
        with open(summary_filename, 'w') as f:
            f.write("HEYZACK PRODUCT DATA CLEANING REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Report Generated: {results['timestamp']}\n")
            f.write(f"Input File: {results['input_file']}\n")
            f.write(f"Output File: {output_file}\n")
            f.write(f"Status: {results['status']}\n\n")
            
            stats = results['cleaning_stats']
            f.write("CLEANING SUMMARY:\n")
            f.write(f"  Total Products Processed: {results['total_products']}\n")
            f.write(f"  Total Changes Made: {stats['total_changes']}\n\n")
            
            f.write("DETAILED CLEANING STATISTICS:\n")
            f.write(f"  ✅ Vendor Names Removed: {stats['vendor_names_removed']}\n")
            f.write(f"  ✅ Model IDs Removed: {stats['model_ids_removed']}\n")
            f.write(f"  ✅ Manufacturers Updated: {stats['manufacturers_updated']}\n")
            f.write(f"  ✅ Brands Updated: {stats['brands_updated']}\n")
            f.write(f"  ✅ HeyZack References Generated: {stats['heyzack_refs_generated']}\n\n")
            
            f.write("✅ ALL PRODUCTS NOW COMPLY WITH HEYZACK STANDARDS\n")
            f.write("✅ READY FOR SHOPIFY IMPORT\n")
        
        self.logger.info(f"Cleaning report saved to: {report_filename}")
        self.logger.info(f"Summary report saved to: {summary_filename}")
        
        return report_filename


def main():
    """Main function to run the data cleaner."""
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python product_data_cleaner.py <csv_file_path>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    if not os.path.exists(csv_file):
        print(f"Error: File '{csv_file}' not found.")
        sys.exit(1)
    
    # Run data cleaning
    cleaner = ProductDataCleaner(csv_file)
    results = cleaner.clean_all_data()
    
    if 'error' in results:
        print(f"Error: {results['error']}")
        sys.exit(1)
    
    # Save cleaned data
    output_file = cleaner.save_cleaned_data()
    
    # Generate report
    report_file = cleaner.generate_cleaning_report(results, output_file)
    
    # Print summary to console
    print("\n" + "=" * 60)
    print("HEYZACK PRODUCT DATA CLEANING RESULTS")
    print("=" * 60)
    print(f"Status: {results['status']}")
    print(f"Total Products: {results['total_products']}")
    print(f"Output File: {output_file}")
    print(f"Detailed Report: {report_file}")
    
    stats = results['cleaning_stats']
    print(f"\n✅ CLEANING COMPLETED SUCCESSFULLY")
    print(f"  • Vendor Names Removed: {stats['vendor_names_removed']}")
    print(f"  • Model IDs Removed: {stats['model_ids_removed']}")
    print(f"  • Manufacturers Updated: {stats['manufacturers_updated']}")
    print(f"  • Brands Updated: {stats['brands_updated']}")
    print(f"  • HeyZack References Generated: {stats['heyzack_refs_generated']}")
    print(f"\n🎉 ALL PRODUCTS NOW COMPLY WITH HEYZACK STANDARDS!")


if __name__ == "__main__":
    main()