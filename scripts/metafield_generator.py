#!/usr/bin/env python3
"""
Metafield Generator for Smart Home Products
Generates missing metafields based on existing data patterns for Shopify integration
"""

import csv
import json
import logging
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Any


class MetafieldGenerator:
    def __init__(self, log_dir: str = "logs", output_dir: str = "intermediate_files", reports_dir: str = "reports"):
        """Initialize the metafield generator with logging and output directories."""
        self.log_dir = log_dir
        self.output_dir = output_dir
        self.reports_dir = reports_dir
        
        # Create directories if they don't exist
        for directory in [self.log_dir, self.output_dir, self.reports_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Setup logging
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(self.log_dir, f"metafield_generation_{timestamp}.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Metafield Generator initialized. Log file:\n {log_file}")
        
        # Metafield definitions for Shopify
        self.metafield_definitions = {
            'technical_specs': {
                'namespace': 'custom',
                'key': 'technical_specifications',
                'type': 'multi_line_text_field',
                'description': 'Technical specifications and features'
            },
            'installation_type': {
                'namespace': 'custom',
                'key': 'installation_type',
                'type': 'single_line_text_field',
                'description': 'Installation method (DIY, Professional, etc.)'
            },
            'power_source': {
                'namespace': 'custom',
                'key': 'power_source',
                'type': 'single_line_text_field',
                'description': 'Power source type'
            },
            'connectivity': {
                'namespace': 'custom',
                'key': 'connectivity',
                'type': 'single_line_text_field',
                'description': 'Communication protocol (WiFi, Bluetooth, etc.)'
            },
            'compatibility': {
                'namespace': 'custom',
                'key': 'compatibility',
                'type': 'multi_line_text_field',
                'description': 'Compatible systems and platforms'
            },
            'warranty_info': {
                'namespace': 'custom',
                'key': 'warranty_information',
                'type': 'single_line_text_field',
                'description': 'Warranty period and coverage'
            },
            'key_benefits': {
                'namespace': 'custom',
                'key': 'key_benefits',
                'type': 'multi_line_text_field',
                'description': 'Main product benefits and selling points'
            },
            'use_cases': {
                'namespace': 'custom',
                'key': 'use_cases',
                'type': 'multi_line_text_field',
                'description': 'Common use cases and applications'
            },
            'setup_difficulty': {
                'namespace': 'custom',
                'key': 'setup_difficulty',
                'type': 'single_line_text_field',
                'description': 'Setup difficulty level (Easy, Medium, Advanced)'
            },
            'smart_home_integration': {
                'namespace': 'custom',
                'key': 'smart_home_integration',
                'type': 'multi_line_text_field',
                'description': 'Smart home platform compatibility'
            }
        }
    
    def extract_technical_specs(self, row: Dict[str, str]) -> str:
        """Extract and format technical specifications."""
        specs = []
        
        # Get specifications from multiple fields
        spec_fields = ['Specification', 'Specs-final', 'Features']
        for field in spec_fields:
            if row.get(field):
                content = row[field].strip()
                if content:
                    # Split by | or newlines and clean
                    parts = re.split(r'[|\n]', content)
                    for part in parts:
                        part = part.strip()
                        if part and len(part) > 5:  # Filter out very short specs
                            specs.append(part)
        
        # Remove duplicates while preserving order
        unique_specs = []
        seen = set()
        for spec in specs:
            spec_lower = spec.lower()
            if spec_lower not in seen:
                seen.add(spec_lower)
                unique_specs.append(spec)
        
        return '\n'.join(unique_specs[:10])  # Limit to top 10 specs
    
    def determine_installation_type(self, row: Dict[str, str]) -> str:
        """Determine installation type based on product information."""
        content = ' '.join([
            row.get('Product Name', ''),
            row.get('Features', ''),
            row.get('Specification', '')
        ]).lower()
        
        if any(keyword in content for keyword in ['battery', 'wireless', 'no wiring', 'plug and play']):
            return 'DIY - Easy Installation'
        elif any(keyword in content for keyword in ['hardwired', 'wired', 'electrical']):
            return 'Professional Installation Recommended'
        elif any(keyword in content for keyword in ['magnetic', 'adhesive', 'stick']):
            return 'DIY - No Tools Required'
        else:
            return 'DIY - Basic Tools Required'
    
    def extract_power_source(self, row: Dict[str, str]) -> str:
        """Extract power source information."""
        content = ' '.join([
            row.get('Power Source', ''),
            row.get('Specification', ''),
            row.get('Features', '')
        ]).lower()
        
        if 'rechargeable battery' in content or 'built-in battery' in content:
            return 'Rechargeable Battery'
        elif 'battery' in content:
            return 'Battery Powered'
        elif 'usb' in content:
            return 'USB Powered'
        elif 'ac' in content or 'mains' in content:
            return 'AC Powered'
        elif 'solar' in content:
            return 'Solar Powered'
        else:
            return 'Multiple Power Options'
    
    def extract_connectivity(self, row: Dict[str, str]) -> str:
        """Extract connectivity/communication protocol."""
        protocol = row.get('Communication Protocol', '').strip()
        if protocol:
            return protocol
        
        content = ' '.join([
            row.get('Specification', ''),
            row.get('Features', '')
        ]).lower()
        
        protocols = []
        if 'wifi' in content or 'wi-fi' in content:
            protocols.append('WiFi')
        if 'bluetooth' in content:
            protocols.append('Bluetooth')
        if 'zigbee' in content:
            protocols.append('Zigbee')
        if 'z-wave' in content:
            protocols.append('Z-Wave')
        
        return ' + '.join(protocols) if protocols else 'Wireless'
    
    def generate_compatibility_info(self, row: Dict[str, str]) -> str:
        """Generate compatibility information."""
        content = ' '.join([
            row.get('Features', ''),
            row.get('Specification', '')
        ]).lower()
        
        compatible_systems = []
        
        if 'alexa' in content:
            compatible_systems.append('Amazon Alexa')
        if 'google' in content:
            compatible_systems.append('Google Assistant')
        if 'apple' in content or 'homekit' in content:
            compatible_systems.append('Apple HomeKit')
        if 'smartthings' in content:
            compatible_systems.append('Samsung SmartThings')
        
        # Add generic compatibility
        if not compatible_systems:
            compatible_systems.append('Most Smart Home Systems')
        
        # Add app compatibility
        compatible_systems.append('iOS and Android Apps')
        
        return '\n'.join(compatible_systems)
    
    def generate_key_benefits(self, row: Dict[str, str]) -> str:
        """Generate key benefits from features."""
        features = row.get('Features', '').strip()
        if not features:
            return ''
        
        # Extract numbered benefits or split by lines
        lines = features.split('\n')
        benefits = []
        
        for line in lines:
            line = line.strip()
            if line:
                # Clean numbered items
                clean_line = re.sub(r'^\d+\.\s*', '', line)
                if len(clean_line) > 10:  # Filter out very short lines
                    benefits.append(clean_line)
        
        return '\n'.join(benefits[:5])  # Top 5 benefits
    
    def generate_use_cases(self, row: Dict[str, str]) -> str:
        """Generate use cases based on product category and features."""
        category = row.get('Sub - Category', '').strip().lower()
        product_name = row.get('Product Name', '').strip().lower()
        
        use_cases = []
        
        if 'camera' in category or 'doorbell' in category:
            use_cases.extend([
                'Monitor front door and deliveries',
                'Two-way communication with visitors',
                'Security surveillance and alerts',
                'Package theft prevention'
            ])
        elif 'security' in category:
            use_cases.extend([
                'Home security monitoring',
                'Intrusion detection and alerts',
                'Remote property surveillance',
                'Peace of mind when away'
            ])
        elif 'lighting' in category:
            use_cases.extend([
                'Automated lighting control',
                'Energy saving and efficiency',
                'Mood and ambiance setting',
                'Security lighting automation'
            ])
        elif 'sensor' in category:
            use_cases.extend([
                'Environmental monitoring',
                'Automated system triggers',
                'Safety and security alerts',
                'Energy optimization'
            ])
        else:
            use_cases.extend([
                'Smart home automation',
                'Remote monitoring and control',
                'Enhanced convenience and security',
                'Energy efficiency improvement'
            ])
        
        return '\n'.join(use_cases[:4])
    
    def determine_setup_difficulty(self, row: Dict[str, str]) -> str:
        """Determine setup difficulty level."""
        content = ' '.join([
            row.get('Features', ''),
            row.get('Specification', '')
        ]).lower()
        
        if any(keyword in content for keyword in ['plug and play', 'no tools', 'magnetic', 'adhesive']):
            return 'Easy'
        elif any(keyword in content for keyword in ['battery', 'wireless', 'app setup']):
            return 'Easy'
        elif any(keyword in content for keyword in ['wiring', 'hardwired', 'electrical']):
            return 'Advanced'
        else:
            return 'Medium'
    
    def generate_smart_home_integration(self, row: Dict[str, str]) -> str:
        """Generate smart home integration information."""
        connectivity = self.extract_connectivity(row)
        compatibility = self.generate_compatibility_info(row)
        
        integration_info = []
        
        if 'WiFi' in connectivity:
            integration_info.append('Direct WiFi connection for reliable performance')
        if 'Bluetooth' in connectivity:
            integration_info.append('Bluetooth connectivity for local control')
        
        # Add platform info
        platforms = compatibility.split('\n')
        if len(platforms) > 1:
            integration_info.append(f'Compatible with {", ".join(platforms[:3])}')
        
        integration_info.append('Easy integration with existing smart home setups')
        
        return '\n'.join(integration_info)
    
    def generate_metafields_for_product(self, row: Dict[str, str]) -> Dict[str, str]:
        """Generate all metafields for a single product."""
        metafields = {}
        
        # Generate each metafield
        metafields['technical_specs'] = self.extract_technical_specs(row)
        metafields['installation_type'] = self.determine_installation_type(row)
        metafields['power_source'] = self.extract_power_source(row)
        metafields['connectivity'] = self.extract_connectivity(row)
        metafields['compatibility'] = self.generate_compatibility_info(row)
        metafields['warranty_info'] = '1 Year Manufacturer Warranty'  # Default
        metafields['key_benefits'] = self.generate_key_benefits(row)
        metafields['use_cases'] = self.generate_use_cases(row)
        metafields['setup_difficulty'] = self.determine_setup_difficulty(row)
        metafields['smart_home_integration'] = self.generate_smart_home_integration(row)
        
        return metafields
    
    def process_csv_file(self, input_file: str) -> tuple[str, Dict]:
        """Process the CSV file and generate metafields for all products."""
        self.logger.info(f"Starting metafield generation: {input_file}")
        
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        # Generate output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        output_file = os.path.join(self.output_dir, f"{base_name}-with-metafields_{timestamp}.csv")
        
        enhanced_products = []
        total_products = 0
        metafields_generated = 0
        
        # Read and process CSV
        with open(input_file, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            # Add metafield columns to fieldnames
            metafield_columns = [f'metafield_{key}' for key in self.metafield_definitions.keys()]
            fieldnames = list(reader.fieldnames) + metafield_columns
            
            for row_num, row in enumerate(reader, 1):
                total_products += 1
                
                try:
                    # Generate metafields for this product
                    metafields = self.generate_metafields_for_product(row)
                    
                    # Add metafields to the row
                    enhanced_row = row.copy()
                    for key, value in metafields.items():
                        enhanced_row[f'metafield_{key}'] = value
                    
                    enhanced_products.append(enhanced_row)
                    metafields_generated += len([v for v in metafields.values() if v.strip()])
                    
                    if row_num % 50 == 0:
                        self.logger.info(f"Processed {row_num}/{total_products} products...")
                        
                except Exception as e:
                    self.logger.error(f"Error processing row {row_num}: {str(e)}")
                    enhanced_products.append(row)  # Keep original if generation fails
        
        self.logger.info(f"Loaded {total_products} products from {input_file}")
        
        # Write enhanced CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(enhanced_products)
        
        self.logger.info(f"Enhanced data with metafields saved to: {output_file}")
        
        # Generate report
        report = {
            'input_file': input_file,
            'output_file': output_file,
            'timestamp': timestamp,
            'total_products': total_products,
            'metafields_generated': metafields_generated,
            'metafield_types': list(self.metafield_definitions.keys()),
            'metafield_definitions': self.metafield_definitions
        }
        
        # Save report
        report_file = os.path.join(self.reports_dir, f"metafield_generation_report_{timestamp}.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Metafield generation report saved to: {report_file}")
        
        # Log summary
        self.logger.info("=== METAFIELD GENERATION COMPLETE ===")
        self.logger.info(f"Total products processed: {total_products}")
        self.logger.info(f"Metafields generated: {metafields_generated}")
        self.logger.info(f"Average metafields per product: {metafields_generated/total_products:.1f}")
        
        print("\n" + "="*60)
        print("METAFIELD GENERATION COMPLETE")
        print("="*60)
        print(f"Input file: {input_file}")
        print(f"Output file: {output_file}")
        print(f"Products processed: {total_products}")
        print(f"Metafields generated: {metafields_generated}")
        print(f"Average metafields per product: {metafields_generated/total_products:.1f}")
        print("="*60)
        
        return output_file, report


def main():
    """Main function to run metafield generation."""
    import sys
    
    # Default input file
    input_file = "product-selection.csv"
    
    # Check if custom input file is provided
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    
    try:
        generator = MetafieldGenerator()
        output_file, report = generator.process_csv_file(input_file)
        
        print(f"\nMetafield generation completed successfully!")
        print(f"Enhanced file: {output_file}")
        print(f"Check the reports directory for detailed analysis.")
        
    except Exception as e:
        print(f"Error during metafield generation: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()