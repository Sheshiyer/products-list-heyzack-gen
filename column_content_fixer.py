#!/usr/bin/env python3
"""
Column Content Fixer - Targeted fix for specific metafield columns
Addresses content misalignment in specific columns with precise content generation
"""

import pandas as pd
import json
from datetime import datetime
from typing import Dict, List

class ColumnContentFixer:
    def __init__(self):
        self.device_profiles = {
            'doorbell': {
                'two_way_audio': 'Crystal-clear two-way communication | Noise cancellation | Echo reduction | Volume control | Mute functionality | Audio recording'
            },
            'camera': {
                'two_way_audio': 'Crystal-clear two-way communication | Noise cancellation | Echo reduction | Volume control | Mute functionality | Audio recording'
            },
            'sensor': {
                'two_way_audio': 'Audio communication capability | Sound detection | Audio alerts | Voice feedback | Sound level monitoring'
            }
        }
    
    def _detect_device_type(self, product_name: str, description: str) -> str:
        """Detect device type from product information"""
        text = f"{product_name} {description}".lower()
        
        if any(keyword in text for keyword in ['doorbell', 'door bell', 'video doorbell']):
            return 'doorbell'
        elif any(keyword in text for keyword in ['camera', 'cam', 'surveillance', 'security cam']):
            return 'camera'
        else:
            return 'sensor'
    
    def fix_two_way_audio_column(self, input_csv: str, output_csv: str):
        """Fix the two-way audio column content specifically"""
        print("🔧 Starting Two-Way Audio Column Fix...")
        print("=" * 50)
        
        # Load the CSV
        print(f"📊 Loading CSV: {input_csv}")
        df = pd.read_csv(input_csv)
        print(f"✅ Loaded {len(df)} rows and {len(df.columns)} columns")
        
        # Find the two-way audio column
        two_way_audio_column = None
        for col in df.columns:
            if 'user_experience.two_way_audio' in col:
                two_way_audio_column = col
                break
        
        if not two_way_audio_column:
            print("❌ Two-way audio column not found!")
            return
        
        print(f"🎯 Found two-way audio column: {two_way_audio_column}")
        
        # Fix each row
        fixed_count = 0
        for index, row in df.iterrows():
            device_type = self._detect_device_type(
                str(row.get('Item Name', '')), 
                str(row.get('Sales Description', ''))
            )
            
            # Generate correct content for two-way audio
            correct_content = self.device_profiles[device_type]['two_way_audio']
            df.at[index, two_way_audio_column] = correct_content
            fixed_count += 1
        
        print(f"✅ Fixed {fixed_count} rows in two-way audio column")
        
        # Save the fixed CSV
        df.to_csv(output_csv, index=False)
        print(f"💾 Fixed CSV saved: {output_csv}")
        
        # Generate fix report
        report = {
            'timestamp': datetime.now().isoformat(),
            'input_file': input_csv,
            'output_file': output_csv,
            'column_fixed': two_way_audio_column,
            'rows_fixed': fixed_count,
            'device_types': {
                'doorbell': len([r for _, r in df.iterrows() if self._detect_device_type(str(r.get('Item Name', '')), str(r.get('Sales Description', ''))) == 'doorbell']),
                'camera': len([r for _, r in df.iterrows() if self._detect_device_type(str(r.get('Item Name', '')), str(r.get('Sales Description', ''))) == 'camera']),
                'sensor': len([r for _, r in df.iterrows() if self._detect_device_type(str(r.get('Item Name', '')), str(r.get('Sales Description', ''))) == 'sensor'])
            },
            'status': 'completed'
        }
        
        report_file = output_csv.replace('.csv', '_two_way_audio_fix_report.json')
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📄 Fix report saved: {report_file}")
        print("🎉 Two-way audio column fix completed!")
        
        return report

def main():
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python column_content_fixer.py <input_csv> <output_csv>")
        sys.exit(1)
    
    input_csv = sys.argv[1]
    output_csv = sys.argv[2]
    
    fixer = ColumnContentFixer()
    fixer.fix_two_way_audio_column(input_csv, output_csv)

if __name__ == "__main__":
    main()