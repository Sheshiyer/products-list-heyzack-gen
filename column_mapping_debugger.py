#!/usr/bin/env python3
"""
Column Mapping Debugger for Intelligent Metafield Generator
Identifies and fixes column misalignment issues in CSV output
"""

import pandas as pd
import json
from typing import Dict, List, Tuple, Any
from datetime import datetime

class ColumnMappingDebugger:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.df = None
        self.metafield_columns = []
        self.mapping_issues = []
        
        # Expected content patterns for key metafields
        self.expected_patterns = {
            'user_experience.two_way_audio': ['two-way', 'communication', 'audio', 'talk', 'conversation', 'crystal-clear'],
            'device.emergency_response': ['emergency', 'alert', 'siren', 'first responder', 'contacts'],
            'smart_home.multi_device_coordination': ['coordination', 'mesh', 'zigbee', 'z-wave', 'hub'],
            'device.trigger_conditions': ['motion', 'temperature', 'humidity', 'light', 'sound', 'trigger'],
            'smart_home.automations': ['automation', 'schedule', 'routine', 'scene', 'rule'],
            'user_experience.mobile_app': ['app', 'mobile', 'smartphone', 'notification', 'remote'],
            'device.power_management': ['battery', 'power', 'energy', 'charging', 'consumption'],
            'smart_home.voice_control': ['voice', 'alexa', 'google', 'siri', 'command', 'speech']
        }
        
    def load_data(self):
        """Load CSV data"""
        print(f"📊 Loading CSV data from {self.csv_file}...")
        try:
            self.df = pd.read_csv(self.csv_file)
            print(f"✅ Loaded {len(self.df)} rows and {len(self.df.columns)} columns")
            return True
        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            return False
    
    def identify_metafield_columns(self) -> List[str]:
        """Identify metafield columns"""
        metafield_cols = []
        for col in self.df.columns:
            if col.startswith('Metafield:'):
                metafield_cols.append(col)
        
        self.metafield_columns = metafield_cols
        print(f"🔍 Found {len(metafield_cols)} metafield columns")
        return metafield_cols
    
    def extract_metafield_key(self, column_name: str) -> str:
        """Extract metafield key from column name"""
        if column_name.startswith('Metafield: '):
            return column_name.replace('Metafield: ', '').strip()
        return column_name
    
    def analyze_content_patterns(self):
        """Analyze content patterns in each metafield column"""
        print("\n🔍 Analyzing content patterns...")
        
        for col in self.metafield_columns:
            metafield_key = self.extract_metafield_key(col)
            
            if metafield_key in self.expected_patterns:
                expected = self.expected_patterns[metafield_key]
                
                # Sample first 5 non-empty rows
                sample_content = []
                for idx, content in enumerate(self.df[col]):
                    if pd.notna(content) and content != '' and len(sample_content) < 5:
                        sample_content.append(str(content).lower())
                
                # Check pattern matches
                pattern_matches = {}
                for pattern in expected:
                    matches = sum(1 for content in sample_content if pattern in content)
                    pattern_matches[pattern] = matches
                
                total_matches = sum(pattern_matches.values())
                match_percentage = (total_matches / (len(sample_content) * len(expected))) * 100 if sample_content else 0
                
                analysis = {
                    'metafield_key': metafield_key,
                    'column': col,
                    'expected_patterns': expected,
                    'sample_content': sample_content,
                    'pattern_matches': pattern_matches,
                    'match_percentage': match_percentage,
                    'is_misaligned': match_percentage < 20  # Less than 20% match indicates misalignment
                }
                
                if analysis['is_misaligned']:
                    self.mapping_issues.append(analysis)
                
                print(f"📋 {metafield_key}: {match_percentage:.1f}% pattern match")
                if analysis['is_misaligned']:
                    print(f"   ⚠️  MISALIGNED - Sample: {sample_content[0][:80]}..." if sample_content else "   ⚠️  MISALIGNED - No content")
    
    def detect_content_swaps(self):
        """Detect if content from one metafield appears in another"""
        print("\n🔄 Detecting content swaps...")
        
        swap_detections = []
        
        for col in self.metafield_columns:
            metafield_key = self.extract_metafield_key(col)
            
            # Get sample content from this column
            sample_content = []
            for content in self.df[col]:
                if pd.notna(content) and content != '' and len(sample_content) < 3:
                    sample_content.append(str(content).lower())
            
            if not sample_content:
                continue
            
            # Check if this content matches patterns from other metafields
            for other_key, other_patterns in self.expected_patterns.items():
                if other_key == metafield_key:
                    continue
                
                matches = 0
                for content in sample_content:
                    for pattern in other_patterns:
                        if pattern in content:
                            matches += 1
                            break
                
                if matches >= 2:  # If 2+ samples match another metafield's patterns
                    swap_detections.append({
                        'current_column': col,
                        'current_key': metafield_key,
                        'likely_source_key': other_key,
                        'confidence': (matches / len(sample_content)) * 100,
                        'sample_content': sample_content[0][:100]
                    })
        
        if swap_detections:
            print("🚨 Content swap detections:")
            for swap in swap_detections:
                print(f"   {swap['current_key']} ← likely from {swap['likely_source_key']} ({swap['confidence']:.1f}% confidence)")
                print(f"      Sample: {swap['sample_content']}...")
        
        return swap_detections
    
    def generate_column_mapping_report(self):
        """Generate detailed column mapping report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'csv_file': self.csv_file,
            'total_metafield_columns': len(self.metafield_columns),
            'misaligned_columns': len(self.mapping_issues),
            'mapping_issues': self.mapping_issues,
            'content_swaps': self.detect_content_swaps(),
            'recommendations': []
        }
        
        # Generate recommendations
        if self.mapping_issues:
            report['recommendations'].append("Column mapping needs to be fixed in the generator")
            report['recommendations'].append("Verify metafield_generators dictionary keys match CSV headers exactly")
            report['recommendations'].append("Check for off-by-one errors in column indexing")
        
        if report['content_swaps']:
            report['recommendations'].append("Content is being written to wrong columns - check CSV writing logic")
            report['recommendations'].append("Verify column order matches metafield generation order")
        
        return report
    
    def save_report(self, report: Dict[str, Any]):
        """Save debugging report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = f"column_mapping_debug_report_{timestamp}.json"
        
        with open(json_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📄 Debug report saved: {json_file}")
        return json_file
    
    def run_debug_analysis(self):
        """Run complete debugging analysis"""
        print("🔧 Starting Column Mapping Debug Analysis...")
        print("=" * 60)
        
        if not self.load_data():
            return False
        
        self.identify_metafield_columns()
        self.analyze_content_patterns()
        
        report = self.generate_column_mapping_report()
        report_file = self.save_report(report)
        
        print("\n📊 SUMMARY:")
        print(f"   Total metafield columns: {report['total_metafield_columns']}")
        print(f"   Misaligned columns: {report['misaligned_columns']}")
        print(f"   Content swaps detected: {len(report['content_swaps'])}")
        
        if report['recommendations']:
            print("\n💡 RECOMMENDATIONS:")
            for rec in report['recommendations']:
                print(f"   • {rec}")
        
        return True

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python column_mapping_debugger.py <csv_file>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    debugger = ColumnMappingDebugger(csv_file)
    debugger.run_debug_analysis()

if __name__ == "__main__":
    main()