#!/usr/bin/env python3
"""
Validator Bug Fix - Identify and fix the validation logic issue
"""

import pandas as pd
import json
from datetime import datetime
from typing import Dict, List

class FixedMetafieldContentValidator:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.df = None
        self.validation_results = {
            'alignment_issues': [],
            'missing_content_issues': [],
            'generic_content_issues': [],
            'total_products': 0,
            'total_metafields': 0
        }
        
        # Expected content patterns
        self.content_patterns = {
            'user_experience.two_way_audio': ['two-way audio', 'communication', 'talk', 'audio', 'conversation']
        }
    
    def load_data(self):
        """Load CSV data"""
        print(f"📊 Loading CSV: {self.csv_file}")
        self.df = pd.read_csv(self.csv_file)
        self.validation_results['total_products'] = len(self.df)
        print(f"✓ Loaded {len(self.df)} products from CSV")
    
    def identify_metafield_columns(self) -> List[str]:
        """Identify all metafield columns"""
        metafield_columns = [col for col in self.df.columns if col.startswith('Metafield:')]
        self.validation_results['total_metafields'] = len(metafield_columns)
        print(f"✓ Found {len(metafield_columns)} metafield columns")
        return metafield_columns
    
    def extract_metafield_key(self, column_name: str) -> str:
        """Extract the metafield key from column name"""
        key_part = column_name.replace('Metafield: ', '').split(' [')[0]
        return key_part
    
    def validate_content_alignment_fixed(self, metafield_columns: List[str]):
        """Fixed validation logic with detailed debugging"""
        print("\n🔍 Validating content alignment (FIXED VERSION)...")
        
        for col in metafield_columns:
            metafield_key = self.extract_metafield_key(col)
            
            # Only check the two-way audio column for now
            if metafield_key != 'user_experience.two_way_audio':
                continue
            
            print(f"\n🎯 Validating column: {col}")
            print(f"🔑 Metafield key: {metafield_key}")
            
            # Check if we have expected patterns for this metafield
            if metafield_key in self.content_patterns:
                expected_patterns = self.content_patterns[metafield_key]
                print(f"📋 Expected patterns: {expected_patterns}")
                
                # Analyze content in this column
                alignment_issues_count = 0
                for idx, content in enumerate(self.df[col]):
                    if pd.isna(content) or content == '':
                        print(f"   Row {idx + 2}: MISSING CONTENT")
                        self.validation_results['missing_content_issues'].append({
                            'row': idx + 2,
                            'column': col,
                            'metafield_key': metafield_key,
                            'issue': 'Missing content'
                        })
                        continue
                    
                    content_str = str(content).lower()
                    
                    # Debug: Show content for first few rows
                    if idx < 3:
                        print(f"   Row {idx + 2}: {content_str[:80]}...")
                    
                    # Check if content matches expected patterns
                    pattern_matches = sum(1 for pattern in expected_patterns if pattern.lower() in content_str)
                    
                    if pattern_matches == 0:
                        alignment_issues_count += 1
                        if idx < 3:  # Debug first few rows
                            print(f"      ❌ ALIGNMENT ISSUE: No patterns matched")
                            for pattern in expected_patterns:
                                found = pattern.lower() in content_str
                                print(f"         '{pattern}' found: {found}")
                        
                        self.validation_results['alignment_issues'].append({
                            'row': idx + 2,
                            'column': col,
                            'metafield_key': metafield_key,
                            'expected_patterns': expected_patterns,
                            'content_preview': content_str[:100] + '...' if len(content_str) > 100 else content_str,
                            'issue': 'Content does not match expected patterns'
                        })
                    else:
                        if idx < 3:  # Debug first few rows
                            print(f"      ✅ VALID: {pattern_matches} patterns matched")
                
                print(f"📊 Column summary: {alignment_issues_count} alignment issues found")
    
    def run_fixed_validation(self):
        """Run the fixed validation process"""
        print("🔍 Starting Fixed Metafield Content Validation...")
        print("=" * 60)
        
        self.load_data()
        metafield_columns = self.identify_metafield_columns()
        self.validate_content_alignment_fixed(metafield_columns)
        
        # Generate summary
        total_issues = (len(self.validation_results['alignment_issues']) + 
                       len(self.validation_results['missing_content_issues']) + 
                       len(self.validation_results['generic_content_issues']))
        
        print(f"\n📊 FIXED VALIDATION COMPLETE")
        print(f"Status: {'COMPLIANT' if total_issues == 0 else 'NON-COMPLIANT'}")
        print(f"Total Issues: {total_issues}")
        print(f"- Alignment Issues: {len(self.validation_results['alignment_issues'])}")
        print(f"- Missing Content: {len(self.validation_results['missing_content_issues'])}")
        print(f"- Generic Content: {len(self.validation_results['generic_content_issues'])}")
        
        return self.validation_results

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python validator_bug_fix.py <csv_file>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    validator = FixedMetafieldContentValidator(csv_file)
    validator.run_fixed_validation()

if __name__ == "__main__":
    main()