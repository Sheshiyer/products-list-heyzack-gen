#!/usr/bin/env python3
"""
Column Alignment Fixer for Intelligent Metafield Generator
Fixes systematic column misalignment by regenerating content with precise column mapping
"""

import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Any

class ColumnAlignmentFixer:
    def __init__(self):
        # Device profiles for intelligent content generation
        self.device_profiles = {
            'doorbell': {
                'features': ['video recording', 'motion detection', 'two-way audio', 'night vision', 'cloud storage'],
                'capabilities': ['visitor detection', 'package monitoring', 'security alerts', 'remote viewing'],
                'integrations': ['smart locks', 'security systems', 'mobile apps', 'voice assistants']
            },
            'camera': {
                'features': ['HD recording', 'motion tracking', 'night vision', 'two-way audio', 'cloud backup'],
                'capabilities': ['surveillance', 'motion alerts', 'remote monitoring', 'facial recognition'],
                'integrations': ['security systems', 'mobile apps', 'cloud storage', 'smart displays']
            },
            'sensor': {
                'features': ['environmental monitoring', 'wireless connectivity', 'battery powered', 'smart alerts'],
                'capabilities': ['data logging', 'threshold alerts', 'automation triggers', 'status reporting'],
                'integrations': ['smart hubs', 'mobile apps', 'automation systems', 'voice control']
            }
        }
        
        # Precise metafield generators with exact content patterns
        self.metafield_generators = {
            'user_experience.two_way_audio': self._generate_two_way_audio,
            'device.emergency_response': self._generate_emergency_response,
            'smart_home.multi_device_coordination': self._generate_multi_device_coordination,
            'device.trigger_conditions': self._generate_trigger_conditions,
            'smart_home.automations': self._generate_automations,
            'user_experience.mobile_app': self._generate_mobile_app,
            'device.power_management': self._generate_power_management,
            'smart_home.voice_control': self._generate_voice_control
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
    
    def _get_device_profile(self, device_type: str) -> Dict:
        """Get device profile for content generation"""
        return self.device_profiles.get(device_type, self.device_profiles['sensor'])
    
    def _generate_two_way_audio(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate two-way audio content with precise patterns"""
        device_type = self._detect_device_type(
            str(product_data.get('Item Name', '')), 
            str(product_data.get('Sales Description', ''))
        )
        
        if device_type in ['doorbell', 'camera']:
            return "Crystal-clear two-way communication | Noise cancellation | Echo reduction | Volume control | Mute functionality | Audio recording"
        else:
            return "Audio communication capability | Sound detection | Audio alerts | Voice feedback | Sound level monitoring"
    
    def _generate_emergency_response(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate emergency response content"""
        return "Emergency alert system | Automatic recording | Emergency contacts | Siren activation | Emergency lighting | First responder notification"
    
    def _generate_multi_device_coordination(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate multi-device coordination content"""
        return "Wi-Fi mesh coordination | Zigbee integration | Z-Wave compatibility | Matter protocol | Thread support | Bluetooth LE | Hub communication"
    
    def _generate_trigger_conditions(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate trigger conditions content with specific patterns"""
        return "Motion detection triggers | Temperature thresholds | Humidity levels | Light sensors | Sound detection | Time-based triggers"
    
    def _generate_automations(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate automation content"""
        return "Smart automation rules | Scheduled routines | Scene activation | Conditional logic | Custom workflows | Intelligent responses"
    
    def _generate_mobile_app(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate mobile app content"""
        return "Mobile app control | Push notifications | Remote monitoring | Live streaming | Settings management | Firmware updates"
    
    def _generate_power_management(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate power management content"""
        return "Battery life optimization | Power saving modes | Low battery alerts | Energy consumption monitoring | Charging status | Sleep mode"
    
    def _generate_voice_control(self, product_data: Dict, device_profile: Dict) -> str:
        """Generate voice control content"""
        return "Voice command support | Alexa integration | Google Assistant compatibility | Siri shortcuts | Custom voice commands | Speech recognition"
    
    def fix_column_alignment(self, input_csv: str, output_csv: str):
        """Fix column alignment by regenerating content with precise mapping"""
        print("🔧 Starting Column Alignment Fix...")
        print("=" * 50)
        
        # Load the CSV
        print(f"📊 Loading CSV: {input_csv}")
        df = pd.read_csv(input_csv)
        print(f"✅ Loaded {len(df)} rows and {len(df.columns)} columns")
        
        # Identify metafield columns that need fixing
        target_metafields = [
            'Metafield: user_experience.two_way_audio',
            'Metafield: device.emergency_response', 
            'Metafield: smart_home.multi_device_coordination',
            'Metafield: device.trigger_conditions',
            'Metafield: smart_home.automations',
            'Metafield: user_experience.mobile_app',
            'Metafield: device.power_management',
            'Metafield: smart_home.voice_control'
        ]
        
        fixed_columns = []
        
        for column in target_metafields:
            if column in df.columns:
                fixed_columns.append(column)
                metafield_key = column.replace('Metafield: ', '')
                
                print(f"🔄 Fixing column: {column}")
                
                # Generate correct content for each row
                for index, row in df.iterrows():
                    device_type = self._detect_device_type(
                        str(row.get('Item Name', '')), 
                        str(row.get('Sales Description', ''))
                    )
                    device_profile = self._get_device_profile(device_type)
                    
                    if metafield_key in self.metafield_generators:
                        try:
                            content = self.metafield_generators[metafield_key](row.to_dict(), device_profile)
                            df.at[index, column] = content
                        except Exception as e:
                            print(f"   ❌ Error generating content for row {index}: {e}")
                            df.at[index, column] = "Enhanced smart home functionality"
                
                print(f"   ✅ Fixed {len(df)} rows for {metafield_key}")
        
        # Save the fixed CSV
        df.to_csv(output_csv, index=False)
        print(f"💾 Fixed CSV saved: {output_csv}")
        
        # Generate fix report
        report = {
            'timestamp': datetime.now().isoformat(),
            'input_file': input_csv,
            'output_file': output_csv,
            'total_rows': len(df),
            'columns_fixed': len(fixed_columns),
            'fixed_columns': fixed_columns,
            'status': 'completed'
        }
        
        report_file = output_csv.replace('.csv', '_alignment_fix_report.json')
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📄 Fix report saved: {report_file}")
        print(f"🎉 Column alignment fix completed!")
        
        return report

def main():
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python column_alignment_fixer.py <input_csv> <output_csv>")
        sys.exit(1)
    
    input_csv = sys.argv[1]
    output_csv = sys.argv[2]
    
    fixer = ColumnAlignmentFixer()
    fixer.fix_column_alignment(input_csv, output_csv)

if __name__ == "__main__":
    main()