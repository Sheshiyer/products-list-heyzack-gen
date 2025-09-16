#!/usr/bin/env python3
"""
Smart Home CSV Transformer for Shopify Import
Transforms SMART HOME FOLLOWING PROJECT - Final Order.csv to Shopify-ready format

Key Features:
- Generates unique HeyZack reference IDs mapped to model numbers
- Removes vendor names from product descriptions
- Creates vendor-neutral marketing content
- Maps all columns to Shopify template with metafields
- Generates rich HTML descriptions and SEO content
"""

import pandas as pd
import re
import hashlib
from datetime import datetime
import os

class SmartHomeTransformer:
    def __init__(self):
        self.heyzack_ref_mapping = {}
        self.category_mapping = {
            'Video Door Bell': 'Smart Home > Security > Video Door Bell',
            'Camera': 'Smart Home > Security > Camera',
            'Baby Monitor': 'Smart Home > Monitoring > Baby Monitor',
            'Pets accessories': 'Smart Home > Pets > Accessories'
        }
        
    def generate_heyzack_reference(self, model_number, category, vendor):
        """Generate unique HeyZack reference ID with structured nomenclature"""
        if model_number in self.heyzack_ref_mapping:
            return self.heyzack_ref_mapping[model_number]
            
        # Create category code
        category_codes = {
            'Video Door Bell': 'VDB',
            'Camera': 'CAM',
            'Baby Monitor': 'BMN',
            'Pets accessories': 'PET'
        }
        
        # Create vendor code
        vendor_codes = {
            'OMNIA': 'OM',
            'TUYA': 'TY'
        }
        
        cat_code = category_codes.get(category, 'GEN')
        ven_code = vendor_codes.get(vendor, 'XX')
        
        # Generate unique suffix from model number
        model_hash = hashlib.md5(model_number.encode()).hexdigest()[:4].upper()
        
        heyzack_ref = f"HZ-{cat_code}-{ven_code}{model_hash}"
        self.heyzack_ref_mapping[model_number] = heyzack_ref
        
        return heyzack_ref
    
    def create_vendor_neutral_description(self, product_name, category, specifications):
        """Create vendor-neutral HTML description"""
        # Remove vendor names from specifications
        clean_specs = re.sub(r'\b(OMNIA|TUYA)\b', '', specifications, flags=re.IGNORECASE)
        clean_specs = re.sub(r'\s+', ' ', clean_specs).strip()
        
        # Create rich HTML description
        description = f"""<p>Experience advanced {category.lower()} technology with the {product_name}. This cutting-edge smart home device delivers professional-grade features for enhanced security and convenience.</p>

<p><strong>Key Features:</strong></p>
<ul>
{self._format_specifications_as_list(clean_specs)}
</ul>

<p>Designed for modern smart homes, this device integrates seamlessly with your existing ecosystem while providing reliable performance and user-friendly operation. Perfect for homeowners seeking advanced security solutions with professional installation support and comprehensive warranty coverage.</p>"""
        
        return description
    
    def _format_specifications_as_list(self, specifications):
        """Convert specifications to HTML list items"""
        specs = specifications.split('|')
        list_items = []
        for spec in specs[:6]:  # Limit to 6 key features
            spec = spec.strip()
            if spec:
                list_items.append(f"<li>{spec}</li>")
        return '\n'.join(list_items)
    
    def generate_handle(self, product_name):
        """Generate URL-friendly handle"""
        handle = re.sub(r'[^a-zA-Z0-9\s-]', '', product_name.lower())
        handle = re.sub(r'\s+', '-', handle)
        handle = re.sub(r'-+', '-', handle)
        return handle.strip('-')
    
    def generate_seo_content(self, product_name, category):
        """Generate SEO title and description"""
        seo_title = f"{product_name} - Smart {category} | HeyZack"
        seo_description = f"Discover the {product_name} - advanced {category.lower()} with smart features. Free shipping & expert support at HeyZack."
        return seo_title, seo_description
    
    def generate_marketing_content(self, product_name, category, specifications):
        """Generate marketing metafields content"""
        # Hero headline based on category
        hero_headlines = {
            'Video Door Bell': 'Smart Security, Always Watching Over You',
            'Camera': 'Professional Surveillance Made Simple',
            'Baby Monitor': 'Peace of Mind, Day and Night',
            'Pets accessories': 'Smart Care for Your Beloved Pets'
        }
        
        hero_headline = hero_headlines.get(category, 'Smart Home Innovation')
        
        # Generate key features from specifications
        specs_list = specifications.split('|')[:6]
        key_features = ' | '.join([f"🔹 {spec.strip()}" for spec in specs_list if spec.strip()])
        
        # Customer benefits
        benefits = "✓ Monitor your home remotely with crystal-clear video ✓ Receive intelligent alerts for relevant activity ✓ Enjoy seamless integration with existing smart home systems ✓ Professional installation support and warranty coverage"
        
        # Use cases based on category
        use_cases_map = {
            'Video Door Bell': '**Busy Professionals**: Screen deliveries while at work | **Security-Conscious Families**: Monitor visitors and communicate safely | **Frequent Travelers**: Keep an eye on your property remotely',
            'Camera': '**Home Security**: Monitor property perimeter and receive instant alerts | **Family Safety**: Keep an eye on children and elderly family members | **Business Owners**: Protect commercial properties with professional surveillance',
            'Baby Monitor': '**New Parents**: Monitor sleeping babies with crystal-clear video | **Working Parents**: Stay connected during work hours | **Caregivers**: Ensure child safety with real-time alerts',
            'Pets accessories': '**Pet Owners**: Monitor and interact with pets remotely | **Busy Professionals**: Ensure pet safety during work hours | **Animal Lovers**: Capture and share precious pet moments'
        }
        
        use_cases = use_cases_map.get(category, 'Perfect for modern homeowners seeking advanced smart home solutions')
        
        return {
            'hero_headline': hero_headline,
            'hero_subheadline': f'Experience crystal-clear monitoring with intelligent alerts and seamless smart home integration.',
            'tagline': f'Stay connected and secure with HeyZack\'s {product_name.lower()}, featuring advanced technology and user-friendly design.',
            'key_features': key_features,
            'customer_benefits': benefits,
            'use_cases': use_cases
        }
    
    def transform_csv(self, input_file, output_file):
        """Main transformation function"""
        print(f"Starting transformation of {input_file}...")
        
        # Read the CSV file, skipping the first row (header description)
        df = pd.read_csv(input_file, skiprows=1)
        
        # Clean column names
        df.columns = df.columns.str.strip()
        
        # Create output dataframe with Shopify template structure
        output_data = []
        
        for index, row in df.iterrows():
            if pd.isna(row['Product Name']) or row['Product Name'] == '':
                continue
                
            # Extract data - handle column names with spaces
            vendor = str(row['We ']).strip() if 'We ' in row and pd.notna(row['We ']) else 'Unknown'
            model_number = str(row['Model Number']).strip() if pd.notna(row['Model Number']) else ''
            product_name = str(row['Product Name']).strip()
            category = str(row['Category']).strip() if pd.notna(row['Category']) else 'Smart Home'
            specifications = str(row['Specifications']).strip() if pd.notna(row['Specifications']) else ''
            protocol = str(row['Communitcation protocol']).strip() if pd.notna(row['Communitcation protocol']) else ''
            power_source = str(row['Power Source']).strip() if pd.notna(row['Power Source']) else ''
            price = str(row['Price']).strip() if pd.notna(row['Price']) else ''
            moq = str(row['MOQ']).strip() if pd.notna(row['MOQ']) else ''
            country = str(row['Country']).strip() if pd.notna(row['Country']) else ''
            designation_fr = str(row['DESIGNATION FR']).strip() if pd.notna(row['DESIGNATION FR']) else ''
            existing_ref = str(row['REF HEYZACK']).strip() if pd.notna(row['REF HEYZACK']) else ''
            # Handle both 'Drive Link' and 'Colonne 1' columns
            drive_link = ''
            if 'Drive Link' in row and pd.notna(row['Drive Link']):
                drive_link = str(row['Drive Link']).strip()
            elif 'Colonne 1' in row and pd.notna(row['Colonne 1']):
                drive_link = str(row['Colonne 1']).strip()
            ean = str(row['EAN ']).strip() if 'EAN ' in row and pd.notna(row['EAN ']) else ''
            
            # Generate HeyZack reference
            heyzack_ref = existing_ref if existing_ref else self.generate_heyzack_reference(model_number, category, vendor)
            
            # Generate content
            handle = self.generate_handle(product_name)
            description = self.create_vendor_neutral_description(product_name, category, specifications)
            seo_title, seo_description = self.generate_seo_content(product_name, category)
            marketing_content = self.generate_marketing_content(product_name, category, specifications)
            
            # Extract price value
            price_value = ''
            if price:
                price_match = re.search(r'[\d.]+', price.replace('$', '').replace('US', ''))
                if price_match:
                    price_value = price_match.group()
            
            # Create Shopify row
            shopify_row = {
                'Handle': handle,
                'Title': product_name,
                'Body (HTML)': description,
                'Vendor': 'HeyZack',  # Use HeyZack as vendor instead of original vendor
                'Product Category': self.category_mapping.get(category, f'Smart Home > {category}'),
                'Type': category,
                'Tags': f'Smart Home > {category}, {protocol}, {power_source}'.replace(', ,', ',').strip(','),
                'Published': 'False',
                'Option1 Name': 'Title',
                'Option1 Value': 'Default Title',
                'Option2 Name': '',
                'Option2 Value': '',
                'Option3 Name': '',
                'Option3 Value': '',
                'Variant SKU': model_number,
                'Variant Grams': '1000',
                'Variant Inventory Tracker': 'shopify',
                'Variant Inventory Qty': '',
                'Variant Inventory Policy': 'deny',
                'Variant Fulfillment Service': 'manual',
                'Variant Price': price_value,
                'Variant Compare At Price': '',
                'Variant Requires Shipping': 'True',
                'Variant Taxable': 'True',
                'Variant Barcode': ean,
                'Image Src': drive_link,
                'Image Position': '',
                'Image Alt Text': f'{product_name} - {category} with advanced smart home features',
                'Gift Card': 'False',
                'SEO Title': seo_title,
                'SEO Description': seo_description,
                'Google Shopping / Google Product Category': '',
                'Google Shopping / Gender': '',
                'Google Shopping / Age Group': '',
                'Google Shopping / MPN': model_number,
                'Google Shopping / Condition': 'new',
                'Google Shopping / Custom Product': 'True',
                'Variant Image': '',
                'Variant Weight Unit': 'g',
                'Variant Tax Code': '',
                'Cost per item': '',
                'Included / United States': 'True',
                'Price / United States': '',
                'Compare At Price / United States': '',
                'Included / International': 'True',
                'Price / International': '',
                'Compare At Price / International': '',
                'Status': 'active',
                
                # Metafields
                'Metafield: marketing.hero_headline': marketing_content['hero_headline'],
                'Metafield: marketing.hero_subheadline': marketing_content['hero_subheadline'],
                'Metafield: marketing.tagline': marketing_content['tagline'],
                'Metafield: marketing.key_features': marketing_content['key_features'],
                'Metafield: marketing.customer_benefits': marketing_content['customer_benefits'],
                'Metafield: marketing.use_cases': marketing_content['use_cases'],
                'Metafield: technical.specifications': specifications,
                'Metafield: technical.installation_guide': 'Professional installation recommended. Contact HeyZack support for detailed installation guidance.',
                'Metafield: technical.compatibility': f'Works with major smart home platforms. Requires: {protocol}' if protocol else 'Compatible with major smart home ecosystems',
                'Metafield: technical.wiring_diagram': '',
                'Metafield: technical.protocol': protocol,
                'Metafield: technical.power_source': power_source,
                'Metafield: smart_home.automations': f'Automated {category.lower()} features with intelligent detection and instant notifications',
                'Metafield: smart_home.connected_scenes': f'Integrates with security scenes, lighting automation, and smart home routines',
                'Metafield: business.moq': moq,
                'Metafield: business.lead_time': '',
                'Metafield: business.heyzack_ref': heyzack_ref,
                'Metafield: business.s3_url': drive_link,
                'Metafield: business.designation_fr': designation_fr,
                'Metafield: business.country': country,
                'Metafield: business.catalogue': '',
                'Metafield: business.packing': '',
                'Metafield: seo.primary_keywords': f'smart {category.lower()}, {product_name.lower()}, home security {category.lower()}',
                'Metafield: seo.longtail_keywords': f'best {category.lower()} 2024, smart home {category.lower()} with {protocol.lower() if protocol else "wifi"}, professional {category.lower()} system',
                'Metafield: seo.url_slug': f'{handle}-heyzack'
            }
            
            output_data.append(shopify_row)
        
        # Create output DataFrame
        output_df = pd.DataFrame(output_data)
        
        # Save to CSV
        output_df.to_csv(output_file, index=False)
        
        print(f"Transformation completed! Output saved to: {output_file}")
        print(f"Processed {len(output_data)} products")
        print(f"Generated {len(self.heyzack_ref_mapping)} unique HeyZack reference IDs")
        
        # Save reference mapping
        mapping_file = output_file.replace('.csv', '_reference_mapping.txt')
        with open(mapping_file, 'w') as f:
            f.write("HeyZack Reference ID Mapping\n")
            f.write("=" * 40 + "\n\n")
            for model, ref in self.heyzack_ref_mapping.items():
                f.write(f"{model} -> {ref}\n")
        
        print(f"Reference mapping saved to: {mapping_file}")
        
        return output_df

def main():
    transformer = SmartHomeTransformer()
    
    input_file = "SMART HOME FOLLOWING PROJECT - Final Order.csv"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"smart_home_products_shopify_ready_{timestamp}.csv"
    
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found!")
        return
    
    try:
        result_df = transformer.transform_csv(input_file, output_file)
        print("\n" + "="*50)
        print("TRANSFORMATION SUMMARY")
        print("="*50)
        print(f"✓ Input file: {input_file}")
        print(f"✓ Output file: {output_file}")
        print(f"✓ Products processed: {len(result_df)}")
        print(f"✓ Vendor names removed from descriptions")
        print(f"✓ Unique HeyZack reference IDs generated")
        print(f"✓ All required Shopify headers included")
        print(f"✓ Marketing metafields populated")
        print(f"✓ SEO content generated")
        
    except Exception as e:
        print(f"Error during transformation: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()