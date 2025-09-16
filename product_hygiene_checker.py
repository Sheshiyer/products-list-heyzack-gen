#!/usr/bin/env python3
"""
Product Hygiene Checker for HeyZack Smart Home Products

This script performs comprehensive hygiene checks on product data to ensure:
1. No vendor names are present in descriptions or metadata
2. No model IDs are referenced in product content
3. All products have proper HeyZack branding
4. Manufacturer fields are correctly set to "HeyZack"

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


class ProductHygieneChecker:
    """
    Comprehensive product data hygiene checker for HeyZack products.
    """
    
    def __init__(self, csv_file_path: str):
        """Initialize the hygiene checker with the CSV file path."""
        self.csv_file_path = csv_file_path
        self.df = None
        self.issues = {
            'vendor_names': [],
            'model_ids': [],
            'missing_heyzack_ref': [],
            'incorrect_manufacturer': [],
            'empty_brand': [],
            'critical_errors': [],
            'warnings': []
        }
        
        # Define patterns to detect
        self.vendor_patterns = [
            r'\b(OMNIA|omnia|Omnia)\b',
            r'\b(TUYA|tuya|Tuya)\b',
            r'\b(XIAOMI|xiaomi|Xiaomi)\b',
            r'\b(HIKVISION|hikvision|Hikvision)\b',
            r'\b(DAHUA|dahua|Dahua)\b',
            r'\b(REOLINK|reolink|Reolink)\b',
            r'\b(ARLO|arlo|Arlo)\b',
            r'\b(RING|ring|Ring)\b',
            r'\b(NEST|nest|Nest)\b',
            r'\b(WYZE|wyze|Wyze)\b'
        ]
        
        # Model ID patterns (IPB, IPC, etc.)
        self.model_id_patterns = [
            r'\bIPB\d{3}\b',
            r'\bIPC\d{3}\b',
            r'\bSF\d{3}[-\w]*\b',
            r'\bSC\d{3}[-\w]*\b',
            r'\b[A-Z]{2,4}\d{3}[-\w]*\b'
        ]
        
        # HeyZack reference patterns
        self.heyzack_patterns = [
            r'HZ-[A-Z]{2,4}-[A-Z0-9]{6,10}',
            r'heyzack',
            r'HeyZack',
            r'HEYZACK'
        ]
        
        # Fields to check for content issues
        self.content_fields = [
            'Item Name', 'Sales Description', 'Purchase Description',
            'Product Type', 'Part Number', 'SKU'
        ]
        
        # Metafield columns (will be detected dynamically)
        self.metafield_columns = []
        
        self.setup_logging()
    
    def setup_logging(self):
        """Set up logging for the hygiene checker."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"logs/product_hygiene_check_{timestamp}.log"
        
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
        self.logger.info(f"Product Hygiene Checker initialized. Log file: {log_filename}")
    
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
    
    def check_vendor_names(self) -> None:
        """Check for vendor name references in all content fields."""
        self.logger.info("Checking for vendor name references...")
        
        for idx, row in self.df.iterrows():
            row_issues = []
            
            # Check all content fields
            for field in self.content_fields:
                if field in self.df.columns and pd.notna(row[field]):
                    content = str(row[field])
                    
                    for pattern in self.vendor_patterns:
                        matches = re.findall(pattern, content, re.IGNORECASE)
                        if matches:
                            row_issues.append({
                                'field': field,
                                'vendor_found': matches,
                                'content_snippet': content[:100] + '...' if len(content) > 100 else content
                            })
            
            # Check metafield columns
            for field in self.metafield_columns:
                if pd.notna(row[field]):
                    content = str(row[field])
                    
                    for pattern in self.vendor_patterns:
                        matches = re.findall(pattern, content, re.IGNORECASE)
                        if matches:
                            row_issues.append({
                                'field': field,
                                'vendor_found': matches,
                                'content_snippet': content[:100] + '...' if len(content) > 100 else content
                            })
            
            if row_issues:
                self.issues['vendor_names'].append({
                    'row_index': idx + 2,  # +2 for 1-based indexing and header
                    'item_name': row.get('Item Name', 'N/A'),
                    'sku': row.get('SKU', 'N/A'),
                    'issues': row_issues
                })
    
    def check_model_ids(self) -> None:
        """Check for model ID references in all content fields."""
        self.logger.info("Checking for model ID references...")
        
        for idx, row in self.df.iterrows():
            row_issues = []
            
            # Check all content fields
            for field in self.content_fields:
                if field in self.df.columns and pd.notna(row[field]):
                    content = str(row[field])
                    
                    for pattern in self.model_id_patterns:
                        matches = re.findall(pattern, content)
                        if matches:
                            row_issues.append({
                                'field': field,
                                'model_ids_found': matches,
                                'content_snippet': content[:100] + '...' if len(content) > 100 else content
                            })
            
            # Check metafield columns
            for field in self.metafield_columns:
                if pd.notna(row[field]):
                    content = str(row[field])
                    
                    for pattern in self.model_id_patterns:
                        matches = re.findall(pattern, content)
                        if matches:
                            row_issues.append({
                                'field': field,
                                'model_ids_found': matches,
                                'content_snippet': content[:100] + '...' if len(content) > 100 else content
                            })
            
            if row_issues:
                self.issues['model_ids'].append({
                    'row_index': idx + 2,
                    'item_name': row.get('Item Name', 'N/A'),
                    'sku': row.get('SKU', 'N/A'),
                    'issues': row_issues
                })
    
    def check_heyzack_references(self) -> None:
        """Check for missing or incorrect HeyZack references."""
        self.logger.info("Checking HeyZack references...")
        
        for idx, row in self.df.iterrows():
            has_heyzack_ref = False
            
            # Check SKU field for HeyZack reference
            if 'SKU' in self.df.columns and pd.notna(row['SKU']):
                sku = str(row['SKU'])
                if any(re.search(pattern, sku, re.IGNORECASE) for pattern in self.heyzack_patterns):
                    has_heyzack_ref = True
            
            # Check Part Number field
            if 'Part Number' in self.df.columns and pd.notna(row['Part Number']):
                part_num = str(row['Part Number'])
                if any(re.search(pattern, part_num, re.IGNORECASE) for pattern in self.heyzack_patterns):
                    has_heyzack_ref = True
            
            if not has_heyzack_ref:
                self.issues['missing_heyzack_ref'].append({
                    'row_index': idx + 2,
                    'item_name': row.get('Item Name', 'N/A'),
                    'sku': row.get('SKU', 'N/A'),
                    'part_number': row.get('Part Number', 'N/A')
                })
    
    def check_manufacturer_branding(self) -> None:
        """Check manufacturer and brand fields for correct HeyZack branding."""
        self.logger.info("Checking manufacturer and brand fields...")
        
        for idx, row in self.df.iterrows():
            # Check Manufacturer field
            if 'Manufacturer' in self.df.columns:
                manufacturer = str(row['Manufacturer']) if pd.notna(row['Manufacturer']) else ''
                if manufacturer.lower() not in ['heyzack', 'HeyZack', 'HEYZACK']:
                    self.issues['incorrect_manufacturer'].append({
                        'row_index': idx + 2,
                        'item_name': row.get('Item Name', 'N/A'),
                        'sku': row.get('SKU', 'N/A'),
                        'current_manufacturer': manufacturer,
                        'expected': 'HeyZack'
                    })
            
            # Check Brand field
            if 'Brand' in self.df.columns:
                brand = str(row['Brand']) if pd.notna(row['Brand']) else ''
                if brand.lower() not in ['heyzack', 'HeyZack', 'HEYZACK']:
                    self.issues['empty_brand'].append({
                        'row_index': idx + 2,
                        'item_name': row.get('Item Name', 'N/A'),
                        'sku': row.get('SKU', 'N/A'),
                        'current_brand': brand,
                        'expected': 'HeyZack'
                    })
    
    def run_all_checks(self) -> Dict[str, Any]:
        """Run all hygiene checks and return comprehensive results."""
        if not self.load_data():
            return {'error': 'Failed to load data'}
        
        self.logger.info("Starting comprehensive hygiene checks...")
        
        # Run all checks
        self.check_vendor_names()
        self.check_model_ids()
        self.check_heyzack_references()
        self.check_manufacturer_branding()
        
        # Generate summary
        summary = {
            'total_products': len(self.df),
            'vendor_name_violations': len(self.issues['vendor_names']),
            'model_id_violations': len(self.issues['model_ids']),
            'missing_heyzack_refs': len(self.issues['missing_heyzack_ref']),
            'incorrect_manufacturers': len(self.issues['incorrect_manufacturer']),
            'incorrect_brands': len(self.issues['empty_brand']),
            'total_issues': sum([
                len(self.issues['vendor_names']),
                len(self.issues['model_ids']),
                len(self.issues['missing_heyzack_ref']),
                len(self.issues['incorrect_manufacturer']),
                len(self.issues['empty_brand'])
            ])
        }
        
        # Determine compliance status
        compliance_status = "COMPLIANT" if summary['total_issues'] == 0 else "NON-COMPLIANT"
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'input_file': self.csv_file_path,
            'compliance_status': compliance_status,
            'summary': summary,
            'detailed_issues': self.issues
        }
        
        self.logger.info(f"Hygiene check completed. Status: {compliance_status}")
        self.logger.info(f"Total issues found: {summary['total_issues']}")
        
        return results
    
    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generate a detailed hygiene report."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"reports/product_hygiene_report_{timestamp}.json"
        
        # Create reports directory if it doesn't exist
        os.makedirs("reports", exist_ok=True)
        
        # Save detailed JSON report
        with open(report_filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Generate human-readable summary
        summary_filename = f"reports/product_hygiene_summary_{timestamp}.txt"
        
        with open(summary_filename, 'w') as f:
            f.write("HEYZACK PRODUCT HYGIENE CHECK REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Report Generated: {results['timestamp']}\n")
            f.write(f"Input File: {results['input_file']}\n")
            f.write(f"Compliance Status: {results['compliance_status']}\n\n")
            
            summary = results['summary']
            f.write("SUMMARY:\n")
            f.write(f"  Total Products Checked: {summary['total_products']}\n")
            f.write(f"  Total Issues Found: {summary['total_issues']}\n\n")
            
            f.write("ISSUE BREAKDOWN:\n")
            f.write(f"  ❌ Vendor Name Violations: {summary['vendor_name_violations']}\n")
            f.write(f"  ❌ Model ID Violations: {summary['model_id_violations']}\n")
            f.write(f"  ❌ Missing HeyZack References: {summary['missing_heyzack_refs']}\n")
            f.write(f"  ❌ Incorrect Manufacturers: {summary['incorrect_manufacturers']}\n")
            f.write(f"  ❌ Incorrect Brands: {summary['incorrect_brands']}\n\n")
            
            if results['compliance_status'] == "NON-COMPLIANT":
                f.write("CRITICAL ISSUES REQUIRING IMMEDIATE ATTENTION:\n")
                f.write("-" * 50 + "\n")
                
                # Vendor name violations
                if self.issues['vendor_names']:
                    f.write(f"\n🚨 VENDOR NAME VIOLATIONS ({len(self.issues['vendor_names'])} products):\n")
                    for issue in self.issues['vendor_names'][:5]:  # Show first 5
                        f.write(f"  Row {issue['row_index']}: {issue['item_name']}\n")
                        for detail in issue['issues']:
                            f.write(f"    - {detail['field']}: Found '{detail['vendor_found']}'\n")
                
                # Model ID violations
                if self.issues['model_ids']:
                    f.write(f"\n🚨 MODEL ID VIOLATIONS ({len(self.issues['model_ids'])} products):\n")
                    for issue in self.issues['model_ids'][:5]:  # Show first 5
                        f.write(f"  Row {issue['row_index']}: {issue['item_name']}\n")
                        for detail in issue['issues']:
                            f.write(f"    - {detail['field']}: Found '{detail['model_ids_found']}'\n")
                
                # Missing HeyZack references
                if self.issues['missing_heyzack_ref']:
                    f.write(f"\n🚨 MISSING HEYZACK REFERENCES ({len(self.issues['missing_heyzack_ref'])} products):\n")
                    for issue in self.issues['missing_heyzack_ref'][:5]:  # Show first 5
                        f.write(f"  Row {issue['row_index']}: {issue['item_name']} (SKU: {issue['sku']})\n")
                
                # Incorrect manufacturers
                if self.issues['incorrect_manufacturer']:
                    f.write(f"\n🚨 INCORRECT MANUFACTURERS ({len(self.issues['incorrect_manufacturer'])} products):\n")
                    for issue in self.issues['incorrect_manufacturer'][:5]:  # Show first 5
                        f.write(f"  Row {issue['row_index']}: {issue['item_name']} - Current: '{issue['current_manufacturer']}'\n")
                
                # Incorrect brands
                if self.issues['empty_brand']:
                    f.write(f"\n🚨 INCORRECT BRANDS ({len(self.issues['empty_brand'])} products):\n")
                    for issue in self.issues['empty_brand'][:5]:  # Show first 5
                        f.write(f"  Row {issue['row_index']}: {issue['item_name']} - Current: '{issue['current_brand']}'\n")
            
            else:
                f.write("✅ ALL PRODUCTS ARE COMPLIANT WITH HEYZACK HYGIENE STANDARDS\n")
        
        self.logger.info(f"Detailed report saved to: {report_filename}")
        self.logger.info(f"Summary report saved to: {summary_filename}")
        
        return report_filename


def main():
    """Main function to run the hygiene checker."""
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python product_hygiene_checker.py <csv_file_path>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    if not os.path.exists(csv_file):
        print(f"Error: File '{csv_file}' not found.")
        sys.exit(1)
    
    # Run hygiene check
    checker = ProductHygieneChecker(csv_file)
    results = checker.run_all_checks()
    
    if 'error' in results:
        print(f"Error: {results['error']}")
        sys.exit(1)
    
    # Generate report
    report_file = checker.generate_report(results)
    
    # Print summary to console
    print("\n" + "=" * 60)
    print("HEYZACK PRODUCT HYGIENE CHECK RESULTS")
    print("=" * 60)
    print(f"Compliance Status: {results['compliance_status']}")
    print(f"Total Products: {results['summary']['total_products']}")
    print(f"Total Issues: {results['summary']['total_issues']}")
    print(f"Detailed Report: {report_file}")
    
    if results['compliance_status'] == "NON-COMPLIANT":
        print("\n🚨 CRITICAL ISSUES FOUND - IMMEDIATE ACTION REQUIRED")
        print(f"  • Vendor Name Violations: {results['summary']['vendor_name_violations']}")
        print(f"  • Model ID Violations: {results['summary']['model_id_violations']}")
        print(f"  • Missing HeyZack References: {results['summary']['missing_heyzack_refs']}")
        print(f"  • Incorrect Manufacturers: {results['summary']['incorrect_manufacturers']}")
        print(f"  • Incorrect Brands: {results['summary']['incorrect_brands']}")
    else:
        print("\n✅ ALL PRODUCTS COMPLY WITH HEYZACK HYGIENE STANDARDS")


if __name__ == "__main__":
    main()