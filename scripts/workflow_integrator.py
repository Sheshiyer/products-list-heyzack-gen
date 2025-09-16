#!/usr/bin/env python3
"""
Workflow Integrator for Smart Home Product Processing
Integrates vendor removal, SEO optimization, and metafield generation into a single workflow
"""

import csv
import json
import logging
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class WorkflowIntegrator:
    def __init__(self, log_dir: str = "logs", output_dir: str = "intermediate_files", reports_dir: str = "reports"):
        """Initialize the workflow integrator."""
        self.log_dir = log_dir
        self.output_dir = output_dir
        self.reports_dir = reports_dir
        self.scripts_dir = "scripts"
        
        # Create directories if they don't exist
        for directory in [self.log_dir, self.output_dir, self.reports_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Setup logging
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(self.log_dir, f"workflow_integration_{timestamp}.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Workflow Integrator initialized. Log file:\n {log_file}")
        
        # Define processing steps
        self.processing_steps = [
            {
                'name': 'Vendor Removal',
                'script': 'vendor_removal_processor.py',
                'description': 'Remove vendor names while preserving Heyzack references'
            },
            {
                'name': 'SEO Optimization',
                'script': 'seo_optimizer.py',
                'description': 'Add SEO-optimized titles, descriptions, and keywords'
            },
            {
                'name': 'Metafield Generation',
                'script': 'metafield_generator.py',
                'description': 'Generate Shopify metafields based on product data'
            }
        ]
    
    def validate_input_file(self, input_file: str) -> bool:
        """Validate that the input file exists and has the expected structure."""
        if not os.path.exists(input_file):
            self.logger.error(f"Input file not found: {input_file}")
            return False
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                headers = reader.fieldnames
                
                # Check for required headers
                required_headers = ['Product Name', 'Heyzack Refeance Number']
                missing_headers = [h for h in required_headers if h not in headers]
                
                if missing_headers:
                    self.logger.error(f"Missing required headers: {missing_headers}")
                    return False
                
                # Count rows
                row_count = sum(1 for _ in reader)
                self.logger.info(f"Input file validated: {row_count} products found")
                return True
                
        except Exception as e:
            self.logger.error(f"Error validating input file: {str(e)}")
            return False
    
    def run_processing_step(self, step: Dict, input_file: str) -> Optional[str]:
        """Run a single processing step and return the output file path."""
        script_path = os.path.join(self.scripts_dir, step['script'])
        
        if not os.path.exists(script_path):
            self.logger.error(f"Script not found: {script_path}")
            return None
        
        self.logger.info(f"Starting {step['name']}: {step['description']}")
        
        try:
            # Run the script
            cmd = [sys.executable, script_path, input_file]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
            
            if result.returncode != 0:
                self.logger.error(f"Error in {step['name']}: {result.stderr}")
                return None
            
            # Parse output to find the generated file
            output_lines = result.stdout.split('\n')
            output_file = None
            
            for line in output_lines:
                if 'Output file:' in line or 'Enhanced file:' in line or 'Optimized file:' in line:
                    # Extract file path from the line
                    parts = line.split(': ', 1)
                    if len(parts) > 1:
                        output_file = parts[1].strip()
                        break
            
            if not output_file:
                # Try to find the most recent file in output directory
                output_files = []
                for file in os.listdir(self.output_dir):
                    if file.endswith('.csv'):
                        file_path = os.path.join(self.output_dir, file)
                        output_files.append((file_path, os.path.getmtime(file_path)))
                
                if output_files:
                    output_file = max(output_files, key=lambda x: x[1])[0]
            
            if output_file and os.path.exists(output_file):
                self.logger.info(f"{step['name']} completed successfully: {output_file}")
                return output_file
            else:
                self.logger.error(f"Could not find output file for {step['name']}")
                return None
                
        except Exception as e:
            self.logger.error(f"Exception in {step['name']}: {str(e)}")
            return None
    
    def generate_final_report(self, input_file: str, final_output: str, step_outputs: List[str]) -> Dict:
        """Generate a comprehensive report of the entire workflow."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Count products in input and output
        input_count = 0
        output_count = 0
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                input_count = sum(1 for _ in csv.DictReader(f))
        except:
            pass
        
        try:
            with open(final_output, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                output_count = sum(1 for _ in reader)
                final_headers = reader.fieldnames
        except:
            final_headers = []
        
        # Analyze enhancements
        enhancements = []
        if any('vendor-cleaned' in f for f in step_outputs):
            enhancements.append('Vendor names removed')
        if any('seo-optimized' in f for f in step_outputs):
            enhancements.append('SEO optimization applied')
        if any('metafields' in f for f in step_outputs):
            enhancements.append('Metafields generated')
        
        report = {
            'workflow_summary': {
                'input_file': input_file,
                'final_output': final_output,
                'timestamp': timestamp,
                'processing_steps': len(self.processing_steps),
                'steps_completed': len(step_outputs)
            },
            'product_statistics': {
                'input_products': input_count,
                'output_products': output_count,
                'success_rate': round((output_count / input_count) * 100, 1) if input_count > 0 else 0
            },
            'enhancements_applied': enhancements,
            'processing_chain': step_outputs,
            'final_structure': {
                'total_columns': len(final_headers) if final_headers else 0,
                'new_columns_added': len([h for h in final_headers if h.startswith(('SEO_', 'metafield_'))]) if final_headers else 0
            },
            'quality_metrics': {
                'vendor_cleaning': 'vendor-cleaned' in str(step_outputs),
                'seo_optimization': 'seo-optimized' in str(step_outputs),
                'metafield_generation': 'metafields' in str(step_outputs)
            }
        }
        
        return report
    
    def process_complete_workflow(self, input_file: str) -> Tuple[Optional[str], Dict]:
        """Process the complete workflow from start to finish."""
        self.logger.info(f"Starting complete workflow processing: {input_file}")
        
        # Validate input
        if not self.validate_input_file(input_file):
            return None, {'error': 'Input file validation failed'}
        
        current_file = input_file
        step_outputs = []
        
        # Process each step
        for i, step in enumerate(self.processing_steps, 1):
            self.logger.info(f"Step {i}/{len(self.processing_steps)}: {step['name']}")
            
            output_file = self.run_processing_step(step, current_file)
            
            if output_file:
                step_outputs.append(output_file)
                current_file = output_file
                self.logger.info(f"Step {i} completed. Output: {output_file}")
            else:
                self.logger.error(f"Step {i} failed. Workflow terminated.")
                break
        
        # Generate final report
        if step_outputs:
            final_output = step_outputs[-1]
            report = self.generate_final_report(input_file, final_output, step_outputs)
            
            # Save report
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = os.path.join(self.reports_dir, f"workflow_complete_report_{timestamp}.json")
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Workflow report saved to: {report_file}")
            
            # Log summary
            self.logger.info("=== COMPLETE WORKFLOW FINISHED ===")
            self.logger.info(f"Input file: {input_file}")
            self.logger.info(f"Final output: {final_output}")
            self.logger.info(f"Steps completed: {len(step_outputs)}/{len(self.processing_steps)}")
            self.logger.info(f"Products processed: {report['product_statistics']['input_products']}")
            self.logger.info(f"Success rate: {report['product_statistics']['success_rate']}%")
            
            print("\n" + "="*70)
            print("COMPLETE WORKFLOW FINISHED")
            print("="*70)
            print(f"Input file: {input_file}")
            print(f"Final output: {final_output}")
            print(f"Steps completed: {len(step_outputs)}/{len(self.processing_steps)}")
            print(f"Products processed: {report['product_statistics']['input_products']}")
            print(f"Success rate: {report['product_statistics']['success_rate']}%")
            print(f"Enhancements applied: {', '.join(report['enhancements_applied'])}")
            print("="*70)
            
            return final_output, report
        else:
            error_report = {'error': 'No processing steps completed successfully'}
            return None, error_report
    
    def create_shopify_ready_export(self, processed_file: str) -> str:
        """Create a comprehensive Shopify-ready export file with all required headers and metafields."""
        if not os.path.exists(processed_file):
            raise FileNotFoundError(f"Processed file not found: {processed_file}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        shopify_file = os.path.join(self.output_dir, f"shopify_complete_export_{timestamp}.csv")
        
        # Define complete Shopify header structure
        shopify_headers = [
            'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Product Category', 'Type', 'Tags', 'Published',
            'Option1 Name', 'Option1 Value', 'Option1 Linked To', 'Option2 Name', 'Option2 Value', 'Option2 Linked To',
            'Option3 Name', 'Option3 Value', 'Option3 Linked To', 'Variant SKU', 'Variant Grams',
            'Variant Inventory Tracker', 'Variant Inventory Qty', 'Variant Inventory Policy',
            'Variant Fulfillment Service', 'Variant Price', 'Variant Compare At Price',
            'Variant Requires Shipping', 'Variant Taxable', 'Variant Barcode', 'Image Src',
            'Image Position', 'Image Alt Text', 'Gift Card', 'SEO Title', 'SEO Description',
            'Google Shopping / Google Product Category', 'Google Shopping / Gender', 'Google Shopping / Age Group',
            'Google Shopping / MPN', 'Google Shopping / Condition', 'Google Shopping / Custom Product',
            'Google Shopping / Custom Label 0', 'Google Shopping / Custom Label 1', 'Google Shopping / Custom Label 2',
            'Google Shopping / Custom Label 3', 'Google Shopping / Custom Label 4',
            'Communication Protocol (product.metafields.custom.communication_protocol)',
            'FAQ\'s (product.metafields.custom.faq_s)', 'Inputs (product.metafields.custom.inputs)',
            'Installation (product.metafields.custom.installation)',
            'Installation Type (product.metafields.custom.installation_type)',
            'Power source (product.metafields.custom.power_source)',
            'Product Feature Boxes 1 (product.metafields.custom.product_feature_boxes_1)',
            'Product Feature Boxes 2 (product.metafields.custom.product_feature_boxes_2)',
            'Product Feature Boxes 3 (product.metafields.custom.product_feature_boxes_3)',
            'Product Feature Boxes 4 (product.metafields.custom.product_feature_boxes_4)',
            'Product Feature Boxes 5 (product.metafields.custom.product_feature_boxes_5)',
            'Product Feature Boxes 6 (product.metafields.custom.product_feature_boxes_6)',
            'Product Label 1 (product.metafields.custom.product_label_1)',
            'Product Label 2 (product.metafields.custom.product_label_2)',
            'Product Label 3 (product.metafields.custom.product_label_3)',
            'Product Label 4 (product.metafields.custom.product_label_4)',
            'Product Showcase 1 (product.metafields.custom.product_showcase_1)',
            'Product Showcase 2 (product.metafields.custom.product_showcase_2)',
            'Product Type (product.metafields.custom.product_type)',
            'Product Video & Thumbnail (product.metafields.custom.product_video_thumbnail)',
            'Technology (product.metafields.custom.technology)',
            'Google: Custom Product (product.metafields.mm-google-shopping.custom_product)',
            'Camera features (product.metafields.shopify.camera-features)',
            'Color (product.metafields.shopify.color-pattern)',
            'Connection method (product.metafields.shopify.connection-method)',
            'Connectivity technology (product.metafields.shopify.connectivity-technology)',
            'Control type (product.metafields.shopify.control-type)',
            'Detector operation mode (product.metafields.shopify.detector-operation-mode)',
            'Detector type (product.metafields.shopify.detector-type)',
            'Material (product.metafields.shopify.material)',
            'Mounting type (product.metafields.shopify.mounting-type)',
            'Power source (product.metafields.shopify.power-source)',
            'Security level (product.metafields.shopify.security-level)',
            'Surveillance camera design (product.metafields.shopify.surveillance-camera-design)',
            'Surveillance camera mounting type (product.metafields.shopify.surveillance-camera-mounting-type)',
            'Switch control type (product.metafields.shopify.switch-control-type)',
            'Complementary products (product.metafields.shopify--discovery--product_recommendation.complementary_products)',
            'Related products (product.metafields.shopify--discovery--product_recommendation.related_products)',
            'Related products settings (product.metafields.shopify--discovery--product_recommendation.related_products_display)',
            'Search product boosts (product.metafields.shopify--discovery--product_search_boost.queries)',
            'Variant Image', 'Variant Weight Unit', 'Variant Tax Code', 'Cost per item', 'Status'
        ]
        
        self.logger.info(f"Creating comprehensive Shopify export: {shopify_file}")
        
        with open(processed_file, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            with open(shopify_file, 'w', newline='', encoding='utf-8') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=shopify_headers)
                writer.writeheader()
                
                for row in reader:
                    # Initialize row with all headers
                    shopify_row = {header: '' for header in shopify_headers}
                    
                    # Use ONLY Heyzack reference number as handle (remove vendor/supplier info)
                    handle = str(row.get('Heyzack Refeance Number', '')).strip()
                    if not handle:
                        handle = f"heyzack-product-{reader.line_num}"
                    
                    # Clean title and description
                    title = str(row.get('SEO_Title', row.get('Product Name', ''))).strip()
                    description = str(row.get('SEO_Description', row.get('Features', ''))).strip()
                    
                    # Extract and calculate prices
                    price = str(row.get('Price', '0')).replace('$', '').strip()
                    try:
                        price = float(price)
                    except:
                        price = 0
                    compare_price = price * 1.5 if price > 0 else 0
                    
                    # Populate basic fields
                    shopify_row.update({
                        'Handle': handle,
                        'Title': title,
                        'Body (HTML)': description,
                        'Vendor': '',  # Explicitly remove vendor
                        'Product Category': row.get('Main Catagory ', ''),
                        'Type': row.get('Sub - Category', ''),
                        'Tags': str(row.get('Meta_Keywords', '')).replace(',', ', '),
                        'Published': 'TRUE',
                        'Option1 Name': 'Title',
                        'Option1 Value': 'Default Title',
                        'Variant SKU': handle,  # Use Heyzack reference as SKU
                        'Variant Inventory Tracker': 'shopify',
                        'Variant Inventory Qty': '100',
                        'Variant Inventory Policy': 'deny',
                        'Variant Fulfillment Service': 'manual',
                        'Variant Price': price,
                        'Variant Compare At Price': compare_price,
                        'Variant Requires Shipping': 'TRUE',
                        'Variant Taxable': 'TRUE',
                        'Image Src': row.get('Image', ''),
                        'Image Position': '1',
                        'Gift Card': 'FALSE',
                        'SEO Title': title,
                        'SEO Description': description,
                        'Google Shopping / Condition': 'new',
                        'Variant Weight Unit': 'kg',
                        'Status': 'active'
                    })
                    
                    # Populate metafields from existing data
                    if 'Communication_Protocol' in row and row['Communication_Protocol']:
                        shopify_row['Communication Protocol (product.metafields.custom.communication_protocol)'] = row['Communication_Protocol']
                    
                    if 'Power_Source' in row and row['Power_Source']:
                        shopify_row['Power source (product.metafields.custom.power_source)'] = row['Power_Source']
                        shopify_row['Power source (product.metafields.shopify.power-source)'] = row['Power_Source']
                    
                    if 'Installation_Type' in row and row['Installation_Type']:
                        shopify_row['Installation Type (product.metafields.custom.installation_type)'] = row['Installation_Type']
                    
                    if 'Technology' in row and row['Technology']:
                        shopify_row['Technology (product.metafields.custom.technology)'] = row['Technology']
                    
                    # Add key features to product feature boxes
                    key_features = str(row.get('Key_Features', '')).split(',')
                    for i, feature in enumerate(key_features[:6], 1):
                        if feature.strip():
                            shopify_row[f'Product Feature Boxes {i} (product.metafields.custom.product_feature_boxes_{i})'] = feature.strip()
                    
                    writer.writerow(shopify_row)
        
        self.logger.info(f"Comprehensive Shopify export created: {shopify_file}")
        return shopify_file


def main():
    """Main function to run the complete workflow."""
    import sys
    
    # Default input file
    input_file = "product-selection.csv"
    
    # Check if custom input file is provided
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    
    try:
        integrator = WorkflowIntegrator()
        final_output, report = integrator.process_complete_workflow(input_file)
        
        if final_output:
            # Create Shopify-ready export
            shopify_file = integrator.create_shopify_ready_export(final_output)
            
            print(f"\n✅ Complete workflow finished successfully!")
            print(f"📁 Final processed file: {final_output}")
            print(f"🛒 Shopify-ready export: {shopify_file}")
            print(f"📊 Check the reports directory for detailed analysis.")
        else:
            print(f"❌ Workflow failed. Check logs for details.")
            if 'error' in report:
                print(f"Error: {report['error']}")
            sys.exit(1)
        
    except Exception as e:
        print(f"❌ Error during workflow processing: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()