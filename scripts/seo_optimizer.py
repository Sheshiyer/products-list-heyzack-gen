#!/usr/bin/env python3
"""
SEO Optimizer for Smart Home Products
Enhances product listings with SEO-optimized titles, descriptions, and metadata
"""

import csv
import json
import logging
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple


class SEOOptimizer:
    def __init__(self, log_dir: str = "logs", output_dir: str = "intermediate_files", reports_dir: str = "reports"):
        """Initialize the SEO optimizer with logging and output directories."""
        self.log_dir = log_dir
        self.output_dir = output_dir
        self.reports_dir = reports_dir
        
        # Create directories if they don't exist
        for directory in [self.log_dir, self.output_dir, self.reports_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Setup logging
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(self.log_dir, f"seo_optimization_{timestamp}.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"SEO Optimizer initialized. Log file:\n {log_file}")
        
        # SEO keywords and patterns for smart home products
        self.smart_home_keywords = [
            "smart home", "home automation", "IoT", "wireless", "wifi", "bluetooth",
            "remote control", "app controlled", "voice control", "alexa", "google home",
            "security", "monitoring", "surveillance", "motion detection", "night vision",
            "energy efficient", "battery powered", "rechargeable", "weatherproof",
            "easy installation", "plug and play", "DIY", "no wiring"
        ]
        
        # Category-specific keywords
        self.category_keywords = {
            "Camera and Doorbell": ["doorbell camera", "video doorbell", "door security", "visitor monitoring", "porch security"],
            "Security": ["home security", "security system", "alarm", "surveillance", "protection"],
            "Lighting": ["smart lighting", "LED", "dimmer", "color changing", "mood lighting"],
            "Sensors": ["motion sensor", "door sensor", "window sensor", "temperature sensor", "humidity sensor"],
            "Switches": ["smart switch", "wall switch", "dimmer switch", "remote switch"],
            "Plugs": ["smart plug", "outlet", "power control", "energy monitoring"],
            "Locks": ["smart lock", "keyless entry", "digital lock", "door lock"],
            "Thermostats": ["smart thermostat", "temperature control", "HVAC", "climate control"]
        }
        
        # Common feature benefits for SEO
        self.feature_benefits = {
            "motion detection": "instant alerts when movement is detected",
            "night vision": "clear visibility even in complete darkness",
            "two-way audio": "communicate with visitors from anywhere",
            "weatherproof": "reliable performance in all weather conditions",
            "battery powered": "wireless installation with long-lasting battery",
            "app control": "control from your smartphone anywhere",
            "voice control": "hands-free operation with voice commands",
            "easy installation": "quick DIY setup without professional help"
        }
    
    def generate_seo_title(self, product_name: str, category: str, key_features: List[str]) -> str:
        """Generate an SEO-optimized product title."""
        # Clean the product name
        title = product_name.strip()
        
        # Add category context if not already present
        category_clean = category.strip() if category else ""
        if category_clean and category_clean.lower() not in title.lower():
            # Add relevant category keywords
            if category_clean in self.category_keywords:
                primary_keyword = self.category_keywords[category_clean][0]
                if primary_keyword.lower() not in title.lower():
                    title = f"{primary_keyword.title()} - {title}"
        
        # Add key feature if it's SEO valuable
        for feature in key_features[:2]:  # Only use top 2 features
            feature_clean = feature.strip().lower()
            if any(keyword in feature_clean for keyword in ["wifi", "wireless", "smart", "hd", "2k", "battery"]):
                if feature_clean not in title.lower():
                    title = f"{title} with {feature.title()}"
                break
        
        # Ensure title is within SEO limits (50-60 characters ideal)
        if len(title) > 60:
            title = title[:57] + "..."
        
        return title
    
    def generate_seo_description(self, product_name: str, features: str, specifications: str, category: str) -> str:
        """Generate an SEO-optimized product description."""
        description_parts = []
        
        # Start with a compelling hook
        category_clean = category.strip() if category else "smart home device"
        hook = f"Transform your home with this advanced {category_clean.lower()}."
        description_parts.append(hook)
        
        # Extract and highlight key benefits
        if features:
            feature_lines = [line.strip() for line in features.split('\n') if line.strip()]
            for line in feature_lines[:3]:  # Use top 3 features
                if line and not line.startswith(('1.', '2.', '3.', '4.', '5.')):
                    description_parts.append(line)
                elif line:
                    # Clean numbered features
                    clean_line = re.sub(r'^\d+\.\s*', '', line)
                    description_parts.append(clean_line)
        
        # Add technical specifications if valuable for SEO
        if specifications:
            spec_keywords = ["wifi", "hd", "2k", "1080p", "battery", "waterproof", "ip65", "ip66"]
            spec_lower = specifications.lower()
            for keyword in spec_keywords:
                if keyword in spec_lower and keyword not in ' '.join(description_parts).lower():
                    description_parts.append(f"Features {keyword.upper()} technology for superior performance.")
                    break
        
        # Add category-specific benefits
        if category in self.category_keywords:
            category_benefit = f"Perfect for {self.category_keywords[category][1]} and home automation."
            description_parts.append(category_benefit)
        
        # Add call to action
        description_parts.append("Easy installation and setup - upgrade your smart home today!")
        
        # Join and optimize length (150-160 characters ideal for meta description)
        description = ' '.join(description_parts)
        if len(description) > 160:
            description = description[:157] + "..."
        
        return description
    
    def extract_key_features(self, features: str, specifications: str) -> List[str]:
        """Extract key features from product information."""
        key_features = []
        
        # Extract from features
        if features:
            feature_lines = [line.strip() for line in features.split('\n') if line.strip()]
            for line in feature_lines:
                # Look for key technical specs
                if any(keyword in line.lower() for keyword in ["wifi", "hd", "2k", "1080p", "battery", "motion", "night vision"]):
                    clean_feature = re.sub(r'^\d+\.\s*', '', line)
                    key_features.append(clean_feature[:50])  # Limit length
        
        # Extract from specifications
        if specifications:
            spec_parts = specifications.split('|')
            for part in spec_parts[:5]:  # Limit to top 5 specs
                part = part.strip()
                if part and len(part) < 50:
                    key_features.append(part)
        
        return key_features[:5]  # Return top 5 features
    
    def generate_meta_keywords(self, product_name: str, category: str, features: List[str]) -> str:
        """Generate meta keywords for SEO."""
        keywords = []
        
        # Add product name words
        name_words = [word.lower() for word in product_name.split() if len(word) > 2]
        keywords.extend(name_words)
        
        # Add category keywords
        if category in self.category_keywords:
            keywords.extend(self.category_keywords[category][:3])
        
        # Add feature-based keywords
        for feature in features:
            feature_words = [word.lower() for word in feature.split() if len(word) > 3]
            keywords.extend(feature_words[:2])
        
        # Add general smart home keywords
        keywords.extend(self.smart_home_keywords[:5])
        
        # Remove duplicates and limit
        unique_keywords = list(dict.fromkeys(keywords))[:15]
        return ', '.join(unique_keywords)
    
    def optimize_product_row(self, row: Dict[str, str]) -> Dict[str, str]:
        """Optimize a single product row for SEO."""
        optimized_row = row.copy()
        
        product_name = row.get('Product Name', '').strip()
        category = row.get('Sub - Category', '').strip()
        features = row.get('Features', '').strip()
        specifications = row.get('Specification', '').strip()
        
        if not product_name:
            return optimized_row
        
        # Extract key features
        key_features = self.extract_key_features(features, specifications)
        
        # Generate SEO-optimized content
        seo_title = self.generate_seo_title(product_name, category, key_features)
        seo_description = self.generate_seo_description(product_name, features, specifications, category)
        meta_keywords = self.generate_meta_keywords(product_name, category, key_features)
        
        # Add SEO fields to the row
        optimized_row['SEO_Title'] = seo_title
        optimized_row['SEO_Description'] = seo_description
        optimized_row['Meta_Keywords'] = meta_keywords
        optimized_row['Key_Features'] = ' | '.join(key_features)
        
        # Optimize existing product name if needed
        if len(product_name) > 60:
            optimized_row['Product Name'] = seo_title
        
        return optimized_row
    
    def process_csv_file(self, input_file: str) -> Tuple[str, Dict]:
        """Process the CSV file and optimize all products for SEO."""
        self.logger.info(f"Starting SEO optimization: {input_file}")
        
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        # Generate output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        output_file = os.path.join(self.output_dir, f"{base_name}-seo-optimized_{timestamp}.csv")
        
        optimized_products = []
        total_products = 0
        optimized_count = 0
        
        # Read and process CSV
        with open(input_file, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            fieldnames = reader.fieldnames + ['SEO_Title', 'SEO_Description', 'Meta_Keywords', 'Key_Features']
            
            for row_num, row in enumerate(reader, 1):
                total_products += 1
                
                try:
                    optimized_row = self.optimize_product_row(row)
                    optimized_products.append(optimized_row)
                    optimized_count += 1
                    
                    if row_num % 50 == 0:
                        self.logger.info(f"Processed {row_num}/{total_products} products...")
                        
                except Exception as e:
                    self.logger.error(f"Error processing row {row_num}: {str(e)}")
                    optimized_products.append(row)  # Keep original if optimization fails
        
        self.logger.info(f"Loaded {total_products} products from {input_file}")
        
        # Write optimized CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(optimized_products)
        
        self.logger.info(f"SEO-optimized data saved to: {output_file}")
        
        # Generate report
        report = {
            'input_file': input_file,
            'output_file': output_file,
            'timestamp': timestamp,
            'total_products': total_products,
            'optimized_products': optimized_count,
            'optimization_rate': round((optimized_count / total_products) * 100, 1) if total_products > 0 else 0,
            'new_fields_added': ['SEO_Title', 'SEO_Description', 'Meta_Keywords', 'Key_Features']
        }
        
        # Save report
        report_file = os.path.join(self.reports_dir, f"seo_optimization_report_{timestamp}.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"SEO optimization report saved to: {report_file}")
        
        # Log summary
        self.logger.info("=== SEO OPTIMIZATION COMPLETE ===")
        self.logger.info(f"Total products processed: {total_products}")
        self.logger.info(f"Products optimized: {optimized_count}")
        self.logger.info(f"Optimization rate: {report['optimization_rate']}%")
        
        print("\n" + "="*60)
        print("SEO OPTIMIZATION COMPLETE")
        print("="*60)
        print(f"Input file: {input_file}")
        print(f"Output file: {output_file}")
        print(f"Products processed: {total_products}")
        print(f"Products optimized: {optimized_count}")
        print(f"Optimization rate: {report['optimization_rate']}%")
        print("="*60)
        
        return output_file, report


def main():
    """Main function to run SEO optimization."""
    import sys
    
    # Default input file
    input_file = "product-selection.csv"
    
    # Check if custom input file is provided
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    
    try:
        optimizer = SEOOptimizer()
        output_file, report = optimizer.process_csv_file(input_file)
        
        print(f"\nSEO optimization completed successfully!")
        print(f"Optimized file: {output_file}")
        print(f"Check the reports directory for detailed analysis.")
        
    except Exception as e:
        print(f"Error during SEO optimization: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()