#!/usr/bin/env python3
"""
Shopify CSV Validator
Validates the generated CSV against Shopify import requirements
"""

import pandas as pd
import re
from datetime import datetime

class ShopifyCSVValidator:
    def __init__(self):
        self.required_headers = [
            'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Product Category', 'Type',
            'Tags', 'Published', 'Option1 Name', 'Option1 Value', 'Variant SKU',
            'Variant Grams', 'Variant Inventory Tracker', 'Variant Inventory Policy',
            'Variant Fulfillment Service', 'Variant Price', 'Variant Compare At Price',
            'Variant Requires Shipping', 'Variant Taxable', 'Variant Barcode',
            'Image Src', 'Image Alt Text', 'SEO Title', 'SEO Description'
        ]
        
        self.metafield_headers = [
            'Metafield: marketing.hero_headline', 'Metafield: marketing.hero_subheadline',
            'Metafield: marketing.tagline', 'Metafield: marketing.key_features',
            'Metafield: marketing.customer_benefits', 'Metafield: marketing.use_cases',
            'Metafield: technical.specifications', 'Metafield: technical.installation_guide',
            'Metafield: technical.compatibility', 'Metafield: technical.wiring_diagram',
            'Metafield: technical.protocol', 'Metafield: technical.power_source',
            'Metafield: smart_home.automations', 'Metafield: smart_home.connected_scenes',
            'Metafield: business.moq', 'Metafield: business.lead_time',
            'Metafield: business.heyzack_ref', 'Metafield: business.s3_url',
            'Metafield: business.designation_fr', 'Metafield: business.country',
            'Metafield: business.catalogue', 'Metafield: business.packing',
            'Metafield: seo.primary_keywords', 'Metafield: seo.longtail_keywords',
            'Metafield: seo.url_slug'
        ]
        
        self.validation_results = {
            'errors': [],
            'warnings': [],
            'info': [],
            'stats': {}
        }
    
    def validate_csv(self, csv_file):
        """Main validation function"""
        print(f"Validating {csv_file}...\n")
        
        try:
            df = pd.read_csv(csv_file)
            
            # Basic structure validation
            self._validate_structure(df)
            
            # Header validation
            self._validate_headers(df)
            
            # Data validation
            self._validate_data(df)
            
            # Shopify-specific validation
            self._validate_shopify_requirements(df)
            
            # Generate validation report
            self._generate_report(csv_file)
            
        except Exception as e:
            self.validation_results['errors'].append(f"Failed to read CSV file: {str(e)}")
            self._generate_report(csv_file)
    
    def _validate_structure(self, df):
        """Validate basic CSV structure"""
        self.validation_results['stats']['total_rows'] = len(df)
        self.validation_results['stats']['total_columns'] = len(df.columns)
        
        if len(df) == 0:
            self.validation_results['errors'].append("CSV file is empty")
        else:
            self.validation_results['info'].append(f"CSV contains {len(df)} products")
        
        # Check for duplicate handles
        duplicate_handles = df[df['Handle'].duplicated()]['Handle'].tolist()
        if duplicate_handles:
            self.validation_results['errors'].append(f"Duplicate handles found: {duplicate_handles}")
        else:
            self.validation_results['info'].append("No duplicate handles found")
    
    def _validate_headers(self, df):
        """Validate required headers are present"""
        missing_required = []
        missing_metafields = []
        
        for header in self.required_headers:
            if header not in df.columns:
                missing_required.append(header)
        
        for header in self.metafield_headers:
            if header not in df.columns:
                missing_metafields.append(header)
        
        if missing_required:
            self.validation_results['errors'].append(f"Missing required headers: {missing_required}")
        else:
            self.validation_results['info'].append("All required Shopify headers present")
        
        if missing_metafields:
            self.validation_results['warnings'].append(f"Missing metafield headers: {missing_metafields}")
        else:
            self.validation_results['info'].append("All metafield headers present")
    
    def _validate_data(self, df):
        """Validate data quality and completeness"""
        # Check required fields are not empty
        required_fields = ['Handle', 'Title', 'Vendor', 'Variant Price']
        
        for field in required_fields:
            if field in df.columns:
                empty_count = df[field].isna().sum() + (df[field] == '').sum()
                if empty_count > 0:
                    self.validation_results['warnings'].append(f"{field}: {empty_count} empty values found")
                else:
                    self.validation_results['info'].append(f"{field}: All values populated")
        
        # Validate handles format
        if 'Handle' in df.columns:
            invalid_handles = []
            for handle in df['Handle'].dropna():
                if not re.match(r'^[a-z0-9-]+$', str(handle)):
                    invalid_handles.append(handle)
            
            if invalid_handles:
                self.validation_results['warnings'].append(f"Invalid handle formats: {invalid_handles[:5]}...")
            else:
                self.validation_results['info'].append("All handles have valid format")
        
        # Validate prices
        if 'Variant Price' in df.columns:
            invalid_prices = []
            for price in df['Variant Price'].dropna():
                if price != '' and not re.match(r'^\d+(\.\d{1,2})?$', str(price)):
                    invalid_prices.append(price)
            
            if invalid_prices:
                self.validation_results['warnings'].append(f"Invalid price formats: {invalid_prices[:5]}...")
            else:
                self.validation_results['info'].append("All prices have valid format")
    
    def _validate_shopify_requirements(self, df):
        """Validate Shopify-specific requirements"""
        # Check vendor neutrality
        if 'Vendor' in df.columns:
            vendors = df['Vendor'].unique()
            if len(vendors) == 1 and vendors[0] == 'HeyZack':
                self.validation_results['info'].append("✓ Vendor field correctly set to 'HeyZack'")
            else:
                self.validation_results['warnings'].append(f"Multiple vendors found: {vendors}")
        
        # Check HeyZack reference IDs
        if 'Metafield: business.heyzack_ref' in df.columns:
            heyzack_refs = df['Metafield: business.heyzack_ref'].dropna()
            unique_refs = heyzack_refs.nunique()
            total_refs = len(heyzack_refs)
            
            if unique_refs == total_refs:
                self.validation_results['info'].append(f"✓ All {total_refs} HeyZack reference IDs are unique")
            else:
                self.validation_results['errors'].append(f"Duplicate HeyZack reference IDs found: {total_refs - unique_refs} duplicates")
            
            # Validate HeyZack reference format
            invalid_refs = []
            for ref in heyzack_refs:
                if not re.match(r'^HZ-[A-Z]{3}-[A-Z0-9]{6}$', str(ref)):
                    invalid_refs.append(ref)
            
            if invalid_refs:
                self.validation_results['warnings'].append(f"Invalid HeyZack reference formats: {invalid_refs[:5]}...")
            else:
                self.validation_results['info'].append("✓ All HeyZack reference IDs have correct format")
        
        # Check for vendor names in descriptions
        if 'Body (HTML)' in df.columns:
            vendor_mentions = []
            vendor_patterns = ['OMNIA', 'TUYA', 'omnia', 'tuya']
            
            for idx, description in df['Body (HTML)'].dropna().items():
                for pattern in vendor_patterns:
                    if pattern in str(description):
                        vendor_mentions.append(f"Row {idx}: {pattern} found in description")
            
            if vendor_mentions:
                self.validation_results['errors'].append(f"Vendor names found in descriptions: {len(vendor_mentions)} instances")
                self.validation_results['errors'].extend(vendor_mentions[:3])  # Show first 3 examples
            else:
                self.validation_results['info'].append("✓ No vendor names found in product descriptions")
    
    def _generate_report(self, csv_file):
        """Generate validation report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"validation_report_{timestamp}.txt"
        
        report_content = f"""SHOPIFY CSV VALIDATION REPORT
{'='*50}
File: {csv_file}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

STATISTICS:
{'-'*20}
Total Products: {self.validation_results['stats'].get('total_rows', 0)}
Total Columns: {self.validation_results['stats'].get('total_columns', 0)}

ERRORS ({len(self.validation_results['errors'])}):
{'-'*20}
"""
        
        if self.validation_results['errors']:
            for error in self.validation_results['errors']:
                report_content += f"❌ {error}\n"
        else:
            report_content += "✅ No errors found!\n"
        
        report_content += f"\nWARNINGS ({len(self.validation_results['warnings'])}):\n{'-'*20}\n"
        
        if self.validation_results['warnings']:
            for warning in self.validation_results['warnings']:
                report_content += f"⚠️  {warning}\n"
        else:
            report_content += "✅ No warnings!\n"
        
        report_content += f"\nINFO ({len(self.validation_results['info'])}):\n{'-'*20}\n"
        
        for info in self.validation_results['info']:
            report_content += f"ℹ️  {info}\n"
        
        # Overall status
        if not self.validation_results['errors']:
            if not self.validation_results['warnings']:
                status = "✅ PERFECT - Ready for Shopify import!"
            else:
                status = "⚠️  GOOD - Minor warnings, but ready for import"
        else:
            status = "❌ ISSUES FOUND - Fix errors before importing"
        
        report_content += f"\nOVERALL STATUS:\n{'-'*20}\n{status}\n"
        
        # Save report
        with open(report_file, 'w') as f:
            f.write(report_content)
        
        # Print summary
        print(report_content)
        print(f"\nDetailed report saved to: {report_file}")
        
        return report_file

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python3 shopify_csv_validator.py <csv_file>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    validator = ShopifyCSVValidator()
    validator.validate_csv(csv_file)

if __name__ == "__main__":
    main()