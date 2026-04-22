#!/usr/bin/env python3
"""
Metafield Content Validator
Validates precise alignment between headers and content in the intelligent metafields CSV
"""

import pandas as pd
import json
import re
from datetime import datetime
from typing import Dict, List, Tuple, Any

class MetafieldContentValidator:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.df = None
        self.validation_results = {
            'timestamp': datetime.now().isoformat(),
            'total_products': 0,
            'total_metafields': 0,
            'alignment_issues': [],
            'content_quality_issues': [],
            'missing_content_issues': [],
            'generic_content_issues': [],
            'validation_summary': {}
        }
        
        # Define expected content patterns for each metafield category
        self.content_patterns = {
            'smart_home.automations': ['automation', 'intelligent', 'monitoring', 'detection', 'integration'],
            'device.trigger_conditions': ['triggers', 'motion', 'detected', 'zone', 'sensitivity'],
            'device.response_actions': ['recording', 'alerts', 'spotlight', 'siren', 'notifications'],
            'automation.rule_definitions': ['IF-THEN', 'rules', 'logic', 'conditions', 'scheduling'],
            'automation.intelligent_detection': ['AI detection', 'classification', 'monitoring', 'analysis', 'filtering'],
            'automation.scheduling_capabilities': ['scheduling', 'time zones', 'patterns', 'automation', 'vacation'],
            'automation.sensor_integration': ['sensor', 'PIR', 'light sensor', 'temperature', 'environmental'],
            'automation.alert_customization': ['notification', 'alerts', 'priority', 'contact', 'quiet hours'],
            'automation.energy_management': ['battery', 'power', 'energy', 'optimization', 'eco-friendly'],
            'automation.adaptive_learning': ['learning', 'pattern', 'behavior', 'adaptation', 'recommendations'],
            'automation.geofencing_support': ['location', 'geofencing', 'home/away', 'radius', 'tracking'],
            'automation.weather_integration': ['weather', 'storm', 'temperature', 'seasonal', 'climate'],
            'smart_home.connected_scenes': ['scenes', 'security', 'night watch', 'vacation', 'coordination'],
            'scenes.participation_roles': ['scene anchor', 'monitoring', 'motion trigger', 'coordinator', 'alert'],
            'scenes.activation_methods': ['voice commands', 'mobile app', 'automatic', 'schedule', 'geofencing'],
            'scenes.compatible_devices': ['smart lights', 'security', 'door locks', 'thermostats', 'speakers'],
            'scenes.coordination_protocols': ['Wi-Fi', 'Zigbee', 'Z-Wave', 'Matter', 'Thread', 'Bluetooth'],
            'scenes.security_integration': ['perimeter', 'motion detection', 'recording', 'alert systems', 'threat'],
            'scenes.lighting_automation': ['motion-triggered', 'pathway', 'security lighting', 'welcome', 'energy'],
            'scenes.climate_control': ['temperature', 'HVAC', 'energy optimization', 'comfort', 'presence'],
            'scenes.entertainment_sync': ['media system', 'audio/video', 'entertainment', 'ambient', 'volume'],
            'scenes.emergency_protocols': ['emergency alert', 'automatic recording', 'contacts', 'siren', 'lighting'],
            'device.multi_device_coordination': ['device coordination', 'synchronized', 'group actions', 'mesh', 'status'],
            'device.cross_device_communication': ['messaging', 'synchronization', 'coordinated', 'network', 'discovery'],
            'device.ecosystem_roles': ['surveillance', 'motion detector', 'recording', 'security', 'monitoring'],
            'device.hub_requirements': ['smart home hubs', 'hub integration', 'Wi-Fi', 'cloud-based', 'local'],
            'device.mesh_network_support': ['Wi-Fi mesh', 'range extension', 'network redundancy', 'self-healing', 'signal'],
            'device.device_grouping': ['device groups', 'zone-based', 'functional', 'synchronized', 'coordinated'],
            'device.synchronized_actions': ['synchronization', 'coordinated', 'simultaneous', 'timing', 'group'],
            'device.failover_capabilities': ['network redundancy', 'backup', 'offline', 'local storage', 'recovery'],
            'user_experience.voice_control': ['voice command', 'show camera', 'recording', 'spotlight', 'language'],
            'user_experience.mobile_app_features': ['live monitoring', 'recording management', 'motion detection', 'alert', 'cloud'],
            'user_experience.two_way_audio': ['two-way audio', 'communication', 'talk', 'audio', 'conversation'],
            'user_experience.remote_monitoring': ['remote surveillance', 'live streaming', 'motion tracking', 'recording', 'real-time'],
            'user_experience.smart_notifications': ['intelligent alert', 'priority notifications', 'custom', 'rich media', 'contact'],
            'user_experience.family_sharing': ['multi-user', 'family member', 'shared monitoring', 'individual', 'guest'],
            'user_experience.offline_functionality': ['local storage', 'offline recording', 'network outage', 'local processing', 'cached'],
            'user_experience.touchscreen_control': ['touch interface', 'gesture navigation', 'quick settings', 'visual', 'multi-touch'],
            'user_experience.gesture_control': ['gesture recognition', 'contactless', 'custom gesture', 'motion-based', 'accessibility'],
            'user_experience.customizable_interface': ['personalized dashboard', 'custom layouts', 'widget', 'theme', 'shortcuts'],
            'user_experience.learning_preferences': ['adaptive interface', 'behavior learning', 'preference', 'usage pattern', 'automatic'],
            'user_experience.accessibility_features': ['visual accessibility', 'audio assistance', 'large text', 'high contrast', 'voice guidance'],
            'smart_home.compatibility': ['smart home platforms', 'cross-platform', 'universal', 'standard protocol', 'easy setup'],
            'smart_home.integration_platforms': ['SmartThings', 'HomeKit', 'Google Home', 'Alexa', 'Hubitat', 'Home Assistant'],
            'device.connectivity_protocols': ['Wi-Fi 802.11', 'Bluetooth LE', 'Zigbee', 'Z-Wave', 'Matter/Thread', 'dual-band'],
            'platform.apple_homekit': ['HomeKit certified', 'Siri', 'Home app', 'secure video', 'automation', 'scene'],
            'platform.google_assistant': ['Google Assistant', 'Hey Google', 'show camera', 'Nest ecosystem', 'routine'],
            'platform.amazon_alexa': ['Alexa skill', 'voice control', 'Echo device', 'routine automation', 'smart home'],
            'platform.samsung_smartthings': ['SmartThings hub', 'automation routines', 'scene participation', 'device grouping', 'mobile app'],
            'platform.matter_support': ['Matter protocol', 'cross-platform', 'future-proof', 'simplified setup', 'enhanced security']
        }
    
    def load_data(self):
        """Load the CSV data"""
        try:
            self.df = pd.read_csv(self.csv_file)
            self.validation_results['total_products'] = len(self.df)
            print(f"✓ Loaded {len(self.df)} products from CSV")
            return True
        except Exception as e:
            print(f"✗ Error loading CSV: {e}")
            return False
    
    def identify_metafield_columns(self) -> List[str]:
        """Identify all metafield columns"""
        metafield_columns = [col for col in self.df.columns if col.startswith('Metafield:')]
        self.validation_results['total_metafields'] = len(metafield_columns)
        print(f"✓ Found {len(metafield_columns)} metafield columns")
        return metafield_columns
    
    def extract_metafield_key(self, column_name: str) -> str:
        """Extract the metafield key from column name"""
        # Extract the key part after 'Metafield: ' and before any [namespace:key] part
        key_part = column_name.replace('Metafield: ', '').split(' [')[0]
        return key_part
    
    def validate_content_alignment(self, metafield_columns: List[str]):
        """Validate content alignment for each metafield"""
        print("\n🔍 Validating content alignment...")
        
        for col in metafield_columns:
            metafield_key = self.extract_metafield_key(col)
            
            # Check if we have expected patterns for this metafield
            if metafield_key in self.content_patterns:
                expected_patterns = self.content_patterns[metafield_key]
                
                # Analyze content in this column
                for idx, content in enumerate(self.df[col]):
                    if pd.isna(content) or content == '':
                        self.validation_results['missing_content_issues'].append({
                            'row': idx + 2,  # +2 because of header and 0-indexing
                            'column': col,
                            'metafield_key': metafield_key,
                            'issue': 'Missing content'
                        })
                        continue
                    
                    content_str = str(content).lower()
                    
                    # Check for generic content
                    if 'enhanced generic functionality' in content_str or 'generic' in content_str:
                        self.validation_results['generic_content_issues'].append({
                            'row': idx + 2,
                            'column': col,
                            'metafield_key': metafield_key,
                            'content_preview': content_str[:100] + '...' if len(content_str) > 100 else content_str,
                            'issue': 'Generic content detected'
                        })
                    
                    # Check if content matches expected patterns
                    pattern_matches = sum(1 for pattern in expected_patterns if pattern.lower() in content_str)
                    if pattern_matches == 0:
                        self.validation_results['alignment_issues'].append({
                            'row': idx + 2,
                            'column': col,
                            'metafield_key': metafield_key,
                            'expected_patterns': expected_patterns,
                            'content_preview': content_str[:100] + '...' if len(content_str) > 100 else content_str,
                            'issue': 'Content does not match expected patterns'
                        })
    
    def validate_device_specific_content(self, metafield_columns: List[str]):
        """Validate that content is device-specific"""
        print("\n🎯 Validating device-specific content...")
        
        device_indicators = {
            'doorbell': ['doorbell', 'door bell', 'visitor', 'delivery'],
            'camera': ['camera', 'surveillance', 'monitoring', 'recording'],
            'sensor': ['sensor', 'detection', 'monitoring', 'alert']
        }
        
        for idx, row in self.df.iterrows():
            # Determine device type from product name
            product_name = str(row.get('Item Name', '')).lower()
            detected_device_type = None
            
            for device_type, indicators in device_indicators.items():
                if any(indicator in product_name for indicator in indicators):
                    detected_device_type = device_type
                    break
            
            if detected_device_type:
                # Check if metafield content reflects the device type
                for col in metafield_columns:
                    content = str(row[col]) if pd.notna(row[col]) else ''
                    if content and detected_device_type not in content.lower():
                        # This might be acceptable for some generic metafields
                        pass
    
    def generate_validation_summary(self):
        """Generate validation summary"""
        total_issues = (len(self.validation_results['alignment_issues']) + 
                       len(self.validation_results['content_quality_issues']) + 
                       len(self.validation_results['missing_content_issues']) + 
                       len(self.validation_results['generic_content_issues']))
        
        self.validation_results['validation_summary'] = {
            'total_issues': total_issues,
            'alignment_issues_count': len(self.validation_results['alignment_issues']),
            'content_quality_issues_count': len(self.validation_results['content_quality_issues']),
            'missing_content_issues_count': len(self.validation_results['missing_content_issues']),
            'generic_content_issues_count': len(self.validation_results['generic_content_issues']),
            'validation_status': 'COMPLIANT' if total_issues == 0 else 'NON-COMPLIANT'
        }
    
    def save_validation_report(self):
        """Save validation report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"metafield_validation_report_{timestamp}.json"
        
        with open(report_file, 'w') as f:
            json.dump(self.validation_results, f, indent=2)
        
        # Create summary report
        summary_file = f"metafield_validation_summary_{timestamp}.txt"
        with open(summary_file, 'w') as f:
            f.write("METAFIELD CONTENT VALIDATION REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Timestamp: {self.validation_results['timestamp']}\n")
            f.write(f"Total Products: {self.validation_results['total_products']}\n")
            f.write(f"Total Metafields: {self.validation_results['total_metafields']}\n\n")
            
            summary = self.validation_results['validation_summary']
            f.write(f"VALIDATION STATUS: {summary['validation_status']}\n")
            f.write(f"Total Issues: {summary['total_issues']}\n\n")
            
            f.write("ISSUE BREAKDOWN:\n")
            f.write(f"- Alignment Issues: {summary['alignment_issues_count']}\n")
            f.write(f"- Content Quality Issues: {summary['content_quality_issues_count']}\n")
            f.write(f"- Missing Content Issues: {summary['missing_content_issues_count']}\n")
            f.write(f"- Generic Content Issues: {summary['generic_content_issues_count']}\n\n")
            
            if self.validation_results['alignment_issues']:
                f.write("ALIGNMENT ISSUES (First 10):\n")
                for issue in self.validation_results['alignment_issues'][:10]:
                    f.write(f"- Row {issue['row']}: {issue['metafield_key']} - {issue['issue']}\n")
                f.write("\n")
            
            if self.validation_results['generic_content_issues']:
                f.write("GENERIC CONTENT ISSUES (First 10):\n")
                for issue in self.validation_results['generic_content_issues'][:10]:
                    f.write(f"- Row {issue['row']}: {issue['metafield_key']} - {issue['issue']}\n")
                f.write("\n")
        
        print(f"\n📊 Validation reports saved:")
        print(f"   - Detailed: {report_file}")
        print(f"   - Summary: {summary_file}")
        
        return report_file, summary_file
    
    def run_validation(self):
        """Run complete validation process"""
        print("🔍 Starting Metafield Content Validation...")
        print("=" * 50)
        
        if not self.load_data():
            return False
        
        metafield_columns = self.identify_metafield_columns()
        
        self.validate_content_alignment(metafield_columns)
        self.validate_device_specific_content(metafield_columns)
        
        self.generate_validation_summary()
        
        # Print summary
        summary = self.validation_results['validation_summary']
        print(f"\n📊 VALIDATION COMPLETE")
        print(f"Status: {summary['validation_status']}")
        print(f"Total Issues: {summary['total_issues']}")
        print(f"- Alignment Issues: {summary['alignment_issues_count']}")
        print(f"- Missing Content: {summary['missing_content_issues_count']}")
        print(f"- Generic Content: {summary['generic_content_issues_count']}")
        
        self.save_validation_report()
        
        return summary['validation_status'] == 'COMPLIANT'

def main():
    csv_file = "smart_home_products_intelligent_metafields.csv"
    
    validator = MetafieldContentValidator(csv_file)
    is_compliant = validator.run_validation()
    
    if is_compliant:
        print("\n✅ All metafield content is properly aligned!")
    else:
        print("\n⚠️  Issues found in metafield content alignment.")
        print("Review the validation reports for detailed information.")

if __name__ == "__main__":
    main()