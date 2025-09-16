#!/usr/bin/env python3
"""
Vendor Removal Processor for HeyZack Product Data
==================================================

This script removes all vendor names from product descriptions, features, and display fields
while maintaining Heyzack reference numbers for internal tracking purposes only.

Key Features:
- Removes vendor names (OMNIA, TUYA, etc.) from all content fields
- Maintains Heyzack reference numbers for internal use
- Preserves product integrity and specifications
- Generates clean content suitable for Shopify export
- Comprehensive logging and validation

Author: HeyZack Product Team
Version: 1.0
"""

import csv
import re
import logging
from datetime import datetime
import os
import json
from typing import Dict, List, Tuple, Optional

class VendorRemovalProcessor:
    """
    Processes product data to remove vendor names while maintaining internal references.
    """
    
    def __init__(self, log_level=logging.INFO):
        """Initialize the processor with logging configuration."""
        self.setup_logging(log_level)
        
        # Vendor patterns to remove (case-insensitive)
        self.vendor_patterns = [
            r'\bOMNIA\b',
            r'\bTUYA\b', 
            r'\bTuya\b',
            r'\bomnia\b',
            r'\btuya\b',
            r'\bOmnia\b',
            # Add more vendor patterns as needed
        ]
        
        # Compiled regex patterns for efficiency
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.vendor_patterns]
        
        # Fields that should be cleaned of vendor names
        self.content_fields = [
            'Product Name',
            'Features',
            'Specification',
            'Specs-final',
            'Sub - Category',
            'Main Catagory ',
            'Potential Supplier',  # Clean supplier names from this field too
            'Item Name',
            'Sales Description', 
            'Specifications',
            'Product Description',
            'Short Description',
            'Long Description',
            'Marketing Description',
            'SEO Description',
            'Meta Description',
            'Product Title',
            'Display Name'
        ]
        
        # Fields to preserve for internal tracking (not for Shopify export)
        self.internal_fields = [
            'Heyzack Refeance Number',
            'HeyZack_Reference',
            'Internal_Reference',
            'Tracking_ID'
        ]
        
        # Statistics tracking
        self.stats = {
            'total_products': 0,
            'products_cleaned': 0,
            'vendor_references_removed': 0,
            'fields_processed': 0
        }
    
    def setup_logging(self, log_level):
        """Setup logging configuration."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"/Users/magenarayan/products/logs/vendor_removal_{timestamp}.log"
        
        # Create logs directory if it doesn't exist
        os.makedirs(os.path.dirname(log_filename), exist_ok=True)
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Vendor Removal Processor initialized. Log file: {log_filename}")
    
    def clean_vendor_references(self, text: str) -> Tuple[str, int]:
        """
        Remove vendor references from text while preserving content integrity.
        
        Args:
            text (str): Input text to clean
            
        Returns:
            Tuple[str, int]: Cleaned text and count of removals
        """
        if not isinstance(text, str) or not text.strip():
            return text, 0
        
        cleaned_text = text
        removal_count = 0
        
        for pattern in self.compiled_patterns:
            matches = pattern.findall(cleaned_text)
            if matches:
                removal_count += len(matches)
                # Replace vendor names with empty string, clean up extra spaces
                cleaned_text = pattern.sub('', cleaned_text)
        
        # Clean up formatting issues caused by removals
        cleaned_text = self._clean_formatting(cleaned_text)
        
        return cleaned_text, removal_count
    
    def _clean_formatting(self, text: str) -> str:
        """Clean up formatting issues after vendor removal."""
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Clean up punctuation issues
        text = re.sub(r'\s*,\s*,', ',', text)  # Double commas
        text = re.sub(r'\s*\|\s*\|', '|', text)  # Double pipes
        text = re.sub(r'^\s*[,|]\s*', '', text)  # Leading punctuation
        text = re.sub(r'\s*[,|]\s*$', '', text)  # Trailing punctuation
        
        # Clean up parentheses and brackets
        text = re.sub(r'\(\s*\)', '', text)  # Empty parentheses
        text = re.sub(r'\[\s*\]', '', text)  # Empty brackets
        
        return text.strip()
    
    def process_product_row(self, row: Dict) -> Tuple[Dict, Dict]:
        """
        Process a single product row to remove vendor references.
        
        Args:
            row (Dict): Product data row
            
        Returns:
            Tuple[Dict, Dict]: Cleaned row and processing stats
        """
        row_stats = {
            'fields_cleaned': 0,
            'vendor_references_removed': 0,
            'heyzack_reference': None
        }
        
        # Extract Heyzack reference for logging
        for field in self.internal_fields:
            if field in row and row[field] and row[field].strip():
                row_stats['heyzack_reference'] = row[field]
                break
        
        # Process content fields
        for field in self.content_fields:
            if field in row and row[field] and row[field].strip():
                original_text = str(row[field])
                cleaned_text, removals = self.clean_vendor_references(original_text)
                
                if removals > 0:
                    row[field] = cleaned_text
                    row_stats['fields_cleaned'] += 1
                    row_stats['vendor_references_removed'] += removals
                    
                    self.logger.debug(f"Cleaned field '{field}' for {row_stats['heyzack_reference']}: {removals} vendor references removed")
        
        return row, row_stats
    
    def process_csv_file(self, input_file: str, output_file: str) -> Dict:
        """
        Process entire CSV file to remove vendor references.
        
        Args:
            input_file (str): Path to input CSV file
            output_file (str): Path to output CSV file
            
        Returns:
            Dict: Processing statistics and results
        """
        self.logger.info(f"Starting vendor removal processing: {input_file}")
        
        try:
            # Read CSV file
            with open(input_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                fieldnames = reader.fieldnames
            
            self.stats['total_products'] = len(rows)
            self.logger.info(f"Loaded {len(rows)} products from {input_file}")
            
            # Process each row
            processed_rows = []
            for index, row in enumerate(rows):
                processed_row, row_stats = self.process_product_row(row)
                processed_rows.append(processed_row)
                
                # Update statistics
                if row_stats['vendor_references_removed'] > 0:
                    self.stats['products_cleaned'] += 1
                
                self.stats['vendor_references_removed'] += row_stats['vendor_references_removed']
                self.stats['fields_processed'] += row_stats['fields_cleaned']
                
                # Log progress for every 100 products
                if (index + 1) % 100 == 0:
                    self.logger.info(f"Processed {index + 1}/{len(rows)} products...")
            
            # Save cleaned data
            with open(output_file, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(processed_rows)
            
            self.logger.info(f"Cleaned data saved to: {output_file}")
            
            # Generate processing report
            report = self._generate_report(input_file, output_file)
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error processing CSV file: {str(e)}")
            raise
    
    def _generate_report(self, input_file: str, output_file: str) -> Dict:
        """Generate processing report."""
        report = {
            'timestamp': datetime.now().isoformat(),
            'input_file': input_file,
            'output_file': output_file,
            'statistics': self.stats.copy(),
            'processing_summary': {
                'success': True,
                'cleanup_percentage': round((self.stats['products_cleaned'] / self.stats['total_products']) * 100, 2) if self.stats['total_products'] > 0 else 0,
                'avg_removals_per_product': round(self.stats['vendor_references_removed'] / self.stats['total_products'], 2) if self.stats['total_products'] > 0 else 0
            }
        }
        
        # Save report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"/Users/magenarayan/products/reports/vendor_removal_report_{timestamp}.json"
        os.makedirs(os.path.dirname(report_file), exist_ok=True)
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        self.logger.info(f"Processing report saved to: {report_file}")
        
        # Log summary
        self.logger.info("=== VENDOR REMOVAL PROCESSING COMPLETE ===")
        self.logger.info(f"Total products processed: {self.stats['total_products']}")
        self.logger.info(f"Products cleaned: {self.stats['products_cleaned']}")
        self.logger.info(f"Vendor references removed: {self.stats['vendor_references_removed']}")
        self.logger.info(f"Fields processed: {self.stats['fields_processed']}")
        self.logger.info(f"Cleanup percentage: {report['processing_summary']['cleanup_percentage']}%")
        
        return report
    
    def validate_heyzack_references(self, rows: List[Dict]) -> List[Dict]:
        """
        Validate that Heyzack reference numbers are preserved and properly formatted.
        
        Args:
            rows (List[Dict]): List of rows to validate
            
        Returns:
            List[Dict]: Validation results
        """
        validation_results = []
        
        for index, row in enumerate(rows):
            result = {
                'row_index': index,
                'heyzack_reference': None,
                'has_reference': False,
                'reference_format_valid': False,
                'issues': []
            }
            
            # Check for Heyzack reference
            for field in self.internal_fields:
                if field in row and row[field] and row[field].strip():
                    result['heyzack_reference'] = row[field]
                    result['has_reference'] = True
                    
                    # Validate format (should start with HZ-)
                    if str(row[field]).startswith('HZ-'):
                        result['reference_format_valid'] = True
                    else:
                        result['issues'].append(f"Invalid reference format: {row[field]}")
                    break
            
            if not result['has_reference']:
                result['issues'].append("No Heyzack reference found")
            
            validation_results.append(result)
        
        return validation_results

def main():
    """Main execution function."""
    processor = VendorRemovalProcessor()
    
    # Define file paths
    input_file = "/Users/magenarayan/products/product-selection.csv"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"/Users/magenarayan/products/intermediate_files/product-selection-vendor-cleaned_{timestamp}.csv"
    
    try:
        # Process the file
        report = processor.process_csv_file(input_file, output_file)
        
        print("\n" + "="*60)
        print("VENDOR REMOVAL PROCESSING COMPLETE")
        print("="*60)
        print(f"Input file: {input_file}")
        print(f"Output file: {output_file}")
        print(f"Products processed: {report['statistics']['total_products']}")
        print(f"Products cleaned: {report['statistics']['products_cleaned']}")
        print(f"Vendor references removed: {report['statistics']['vendor_references_removed']}")
        print(f"Cleanup percentage: {report['processing_summary']['cleanup_percentage']}%")
        print("="*60)
        
        return output_file
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

if __name__ == "__main__":
    main()