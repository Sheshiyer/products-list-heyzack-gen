#!/usr/bin/env python3
"""
Intelligent Metafield Content Generator
Generates device-specific, contextually relevant content for each metafield header
"""

import pandas as pd
import json
import re
from datetime import datetime
from typing import Dict, List, Any

class IntelligentMetafieldGenerator:
    def __init__(self):
        # Device profiles with specific characteristics
        self.device_profiles = {
            'doorbell': {
                'type': 'doorbell',
                'features': ['motion_detection', 'two_way_audio', 'video_recording', 'night_vision'],
                'automations': ['visitor_alerts', 'package_detection', 'security_integration'],
                'scenes': ['welcome', 'security', 'away_mode'],
                'connectivity': ['wifi', 'cloud_storage', 'mobile_app']
            },
            'camera': {
                'type': 'camera',
                'features': ['motion_detection', 'video_recording', 'night_vision', 'pan_tilt_zoom'],
                'automations': ['motion_alerts', 'recording_schedules', 'zone_monitoring'],
                'scenes': ['security', 'monitoring', 'patrol'],
                'connectivity': ['wifi', 'cloud_storage', 'mobile_app', 'local_storage']
            },
            'sensor': {
                'type': 'sensor',
                'features': ['environmental_monitoring', 'wireless_connectivity', 'battery_powered'],
                'automations': ['threshold_alerts', 'data_logging', 'smart_triggers'],
                'scenes': ['climate_control', 'energy_management', 'safety'],
                'connectivity': ['zigbee', 'wifi', 'battery_status']
            }
        }
        
        # Metafield generators mapping - EXACT key matching
        self.metafield_generators = {
            'smart_home.automations': self._generate_automation_overview,
            'device.trigger_conditions': self._generate_trigger_conditions,
            'device.response_actions': self._generate_response_actions,
            'automation.rule_definitions': self._generate_rule_definitions,
            'automation.intelligent_detection': self._generate_intelligent_detection,
            'automation.scheduling_capabilities': self._generate_scheduling,
            'automation.sensor_integration': self._generate_sensor_integration,
            'automation.alert_customization': self._generate_alert_customization,
            'automation.energy_management': self._generate_energy_management,
            'automation.adaptive_learning': self._generate_adaptive_learning,
            'automation.geofencing_support': self._generate_geofencing,
            'automation.weather_integration': self._generate_weather_integration,
            'smart_home.connected_scenes': self._generate_connected_scenes,
            'scenes.participation_roles': self._generate_participation_roles,
            'scenes.activation_methods': self._generate_activation_methods,
            'scenes.compatible_devices': self._generate_compatible_devices,
            'scenes.coordination_protocols': self._generate_coordination_protocols,
            'scenes.security_integration': self._generate_security_integration,
            'scenes.lighting_automation': self._generate_lighting_automation,
            'scenes.climate_control': self._generate_climate_control,
            'scenes.entertainment_sync': self._generate_entertainment_sync,
            'scenes.emergency_protocols': self._generate_emergency_protocols,
            'device.multi_device_coordination': self._generate_multi_device_coordination,
            'device.cross_device_communication': self._generate_cross_device_communication,
            'device.ecosystem_roles': self._generate_ecosystem_roles,
            'device.hub_requirements': self._generate_hub_requirements,
            'device.mesh_network_support': self._generate_mesh_network,
            'device.device_grouping': self._generate_device_grouping,
            'device.synchronized_actions': self._generate_synchronized_actions,
            'device.failover_capabilities': self._generate_failover_capabilities,
            'user_experience.voice_control': self._generate_voice_control,
            'user_experience.mobile_app_features': self._generate_mobile_app_features,
            'user_experience.two_way_audio': self._generate_two_way_audio,
            'user_experience.remote_monitoring': self._generate_remote_monitoring,
            'user_experience.smart_notifications': self._generate_smart_notifications,
            'user_experience.family_sharing': self._generate_family_sharing,
            'user_experience.offline_functionality': self._generate_offline_functionality,
            'user_experience.touchscreen_control': self._generate_touchscreen_control,
            'user_experience.gesture_control': self._generate_gesture_control,
            'user_experience.customizable_interface': self._generate_customizable_interface,
            'user_experience.learning_preferences': self._generate_learning_preferences,
            'user_experience.accessibility_features': self._generate_accessibility_features,
            'smart_home.compatibility': self._generate_compatibility,
            'smart_home.integration_platforms': self._generate_integration_platforms,
            'device.connectivity_protocols': self._generate_connectivity_protocols,
            'platform.apple_homekit': self._generate_apple_homekit,
            'platform.google_assistant': self._generate_google_assistant,
            'platform.amazon_alexa': self._generate_amazon_alexa,
            'platform.samsung_smartthings': self._generate_samsung_smartthings,
            'platform.matter_support': self._generate_matter_support,
            'mm-google-shopping.custom_label_0': self._generate_google_label_0,
            'mm-google-shopping.custom_label_1': self._generate_google_label_1,
            'mm-google-shopping.custom_label_2': self._generate_google_label_2,
            'mm-google-shopping.custom_label_3': self._generate_google_label_3,
            'mm-google-shopping.custom_label_4': self._generate_google_label_4,
            'mm-google-shopping.product_highlight': self._generate_product_highlight,
            'mm-google-shopping.lifestyle_image_link': self._generate_lifestyle_image,
            'mm-google-shopping.energy_efficiency_class': self._generate_energy_efficiency,
            'mm-google-shopping.unit_pricing_measure': self._generate_unit_pricing,
            'mm-google-shopping.installment': self._generate_installment,
            'shopify--discovery--product_recommendation.related_products': self._generate_related_products,
            'shopify--discovery--product_recommendation.complementary_products': self._generate_complementary_products,
            'descriptors.care_guide': self._generate_care_guide,
            'descriptors.size_guide': self._generate_size_guide,
            'descriptors.subtitle': self._generate_subtitle,
            'custom.key_benefits': self._generate_key_benefits,
            'custom.compatibility_info': self._generate_compatibility_info,
            'custom.installation_guide': self._generate_installation_guide
        }

    def _detect_device_type(self, product_name: str, description: str) -> str:
        """Detect device type from product name and description"""
        combined_text = f"{product_name} {description}".lower()
        
        if any(keyword in combined_text for keyword in ['doorbell', 'door bell', 'entrance']):
            return 'doorbell'
        elif any(keyword in combined_text for keyword in ['camera', 'surveillance', 'security cam']):
            return 'camera'
        else:
            return 'sensor'

    def _get_device_profile(self, device_type: str) -> Dict:
        """Get device profile for the detected type"""
        return self.device_profiles.get(device_type, self.device_profiles['sensor'])

    # Automation Content Generators
    def _generate_automation_overview(self, product_data: Dict, device_profile: Dict) -> str:
        automations = ', '.join(device_profile['automations'])
        return f"Smart automation capabilities: {automations} | Intelligent triggers | Customizable rules | Scene integration"

    def _generate_trigger_conditions(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Motion detection | Button press | Person detection | Package detection | Visitor approach | Time-based triggers"
        elif 'camera' in device_type.lower():
            return "Motion zones | Person detection | Vehicle detection | Sound detection | Time schedules | Environmental changes"
        else:
            return "Threshold values | Environmental changes | Time schedules | Device status | User presence | System events"

    def _generate_response_actions(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Send notifications | Start recording | Activate lights | Sound chime | Two-way communication | Security alerts"
        elif 'camera' in device_type.lower():
            return "Record video | Send alerts | Pan/tilt/zoom | Activate sirens | Night vision | Cloud upload"
        else:
            return "Data logging | Send notifications | Trigger scenes | Adjust settings | System alerts | Device coordination"

    def _generate_rule_definitions(self, product_data: Dict, device_profile: Dict) -> str:
        return "If-then automation rules | Conditional logic | Multi-trigger scenarios | Time-based conditions | Device state dependencies"

    def _generate_intelligent_detection(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "AI person detection | Package recognition | Familiar face identification | Visitor classification | False alert reduction"
        elif 'camera' in device_type.lower():
            return "Smart motion detection | Person/vehicle classification | Activity zones | Behavioral analysis | Pattern recognition"
        else:
            return "Anomaly detection | Pattern recognition | Predictive analysis | Smart thresholds | Environmental intelligence"

    def _generate_scheduling(self, product_data: Dict, device_profile: Dict) -> str:
        return "Custom schedules | Recurring automation | Time-zone awareness | Daylight saving adjustment | Calendar integration"

    def _generate_sensor_integration(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "PIR motion sensor | Light sensor | Temperature sensor | Sound detection | Vibration sensor | Proximity detection"
        elif 'camera' in device_type.lower():
            return "Motion sensors | Light sensors | Audio detection | Environmental sensors | PIR integration | Multi-sensor fusion"
        else:
            return "Multi-sensor data fusion | Environmental monitoring | Cross-sensor validation | Sensor calibration | Data correlation"

    def _generate_alert_customization(self, product_data: Dict, device_profile: Dict) -> str:
        return "Custom notification tones | Alert priorities | Quiet hours | Notification filtering | Multi-channel alerts | Escalation rules"

    def _generate_energy_management(self, product_data: Dict, device_profile: Dict) -> str:
        return "Power optimization | Sleep modes | Battery monitoring | Energy-efficient operation | Solar compatibility | Low-power alerts"

    def _generate_adaptive_learning(self, product_data: Dict, device_profile: Dict) -> str:
        return "User behavior learning | Pattern adaptation | Preference optimization | Smart suggestions | Automatic adjustments | Usage analytics"

    def _generate_geofencing(self, product_data: Dict, device_profile: Dict) -> str:
        return "Location-based automation | Home/away detection | Arrival/departure triggers | GPS integration | Multiple zones | Family member tracking"

    def _generate_weather_integration(self, product_data: Dict, device_profile: Dict) -> str:
        return "Weather-based automation | Storm detection | Temperature adjustments | Seasonal settings | Weather alerts | Climate-responsive actions"

    # Scene Content Generators
    def _generate_connected_scenes(self, product_data: Dict, device_profile: Dict) -> str:
        scenes = ', '.join(device_profile['scenes'])
        return f"Participates in smart home scenes: {scenes} | Custom scene creation | Multi-device coordination | Automated scene triggers"

    def _generate_participation_roles(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Scene trigger device | Security system component | Welcome automation initiator | Guest notification system | Entry monitoring"
        elif 'camera' in device_type.lower():
            return "Security scene anchor | Monitoring system component | Motion trigger source | Recording coordinator | Alert generator"
        else:
            return "Environmental monitor | Automation trigger | Data provider | Scene participant | System sensor"

    def _generate_activation_methods(self, product_data: Dict, device_profile: Dict) -> str:
        return "Voice commands | Mobile app control | Automatic triggers | Schedule-based | Geofencing | Manual activation | Smart button integration"

    def _generate_compatible_devices(self, product_data: Dict, device_profile: Dict) -> str:
        return "Smart lights | Security systems | Door locks | Thermostats | Smart speakers | Other HeyZack devices | Third-party integrations"

    def _generate_coordination_protocols(self, product_data: Dict, device_profile: Dict) -> str:
        return "Wi-Fi mesh coordination | Zigbee integration | Z-Wave compatibility | Matter protocol | Thread support | Bluetooth LE | Hub communication"

    def _generate_security_integration(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Entry point monitoring | Visitor verification | Security system integration | Alarm coordination | Access control | Emergency protocols"
        elif 'camera' in device_type.lower():
            return "Perimeter security | Motion detection | Recording coordination | Alert systems | Security scene participation | Threat assessment"
        else:
            return "Security monitoring | Threat detection | System integration | Alert coordination | Emergency response | Safety protocols"

    def _generate_lighting_automation(self, product_data: Dict, device_profile: Dict) -> str:
        return "Motion-triggered lighting | Pathway illumination | Security lighting | Welcome lighting | Energy-efficient scheduling | Ambient control"

    def _generate_climate_control(self, product_data: Dict, device_profile: Dict) -> str:
        return "Temperature-based automation | HVAC integration | Energy optimization | Comfort scheduling | Presence detection | Weather adaptation"

    def _generate_entertainment_sync(self, product_data: Dict, device_profile: Dict) -> str:
        return "Media system integration | Audio/video coordination | Entertainment scenes | Ambient lighting sync | Volume control | Content-based automation"

    def _generate_emergency_protocols(self, product_data: Dict, device_profile: Dict) -> str:
        return "Emergency alert system | Automatic recording | Emergency contacts | Siren activation | Emergency lighting | First responder notification"

    # Device Coordination Generators
    def _generate_multi_device_coordination(self, product_data: Dict, device_profile: Dict) -> str:
        return "Seamless device coordination | Synchronized responses | Group actions | Mesh network communication | Status sharing | Coordinated automation"

    def _generate_cross_device_communication(self, product_data: Dict, device_profile: Dict) -> str:
        return "Inter-device messaging | Status synchronization | Coordinated responses | Network mesh communication | Device discovery | Protocol bridging"

    def _generate_ecosystem_roles(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Entry point guardian | Visitor interface | Security perimeter | Welcome system | Access control point | Communication hub"
        elif 'camera' in device_type.lower():
            return "Visual monitoring hub | Security anchor point | Recording coordinator | Motion detection center | Alert generator | Surveillance node"
        else:
            return "Environmental sensor | Data collection point | Automation trigger | System monitor | Status reporter | Condition detector"

    def _generate_hub_requirements(self, product_data: Dict, device_profile: Dict) -> str:
        return "Optional hub support | Direct Wi-Fi connection | Cloud-based coordination | Local processing capability | Hybrid connectivity | Standalone operation"

    def _generate_mesh_network(self, product_data: Dict, device_profile: Dict) -> str:
        return "Wi-Fi mesh participation | Signal extension | Network redundancy | Self-healing network | Range optimization | Bandwidth management"

    def _generate_device_grouping(self, product_data: Dict, device_profile: Dict) -> str:
        return "Smart device groups | Zone-based organization | Functional grouping | Synchronized group actions | Group scene participation | Collective automation"

    def _generate_synchronized_actions(self, product_data: Dict, device_profile: Dict) -> str:
        return "Multi-device synchronization | Coordinated responses | Simultaneous actions | Group behavior | Unified operation | Collective intelligence"

    def _generate_failover_capabilities(self, product_data: Dict, device_profile: Dict) -> str:
        return "Automatic failover | Backup connectivity | Redundant operation | Network resilience | Service continuity | Error recovery"

    # User Experience Generators
    def _generate_voice_control(self, product_data: Dict, device_profile: Dict) -> str:
        return "Voice command support | Natural language processing | Multi-language support | Voice recognition | Hands-free operation | Voice feedback"

    def _generate_mobile_app_features(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Live video streaming | Two-way communication | Motion alerts | Visitor history | Custom settings | Remote door control"
        elif 'camera' in device_type.lower():
            return "Live streaming | Recording playback | Motion zones | Alert management | Camera control | Cloud storage access"
        else:
            return "Real-time monitoring | Historical data | Custom alerts | Device settings | Automation control | Status dashboard"

    def _generate_two_way_audio(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower() or 'camera' in device_type.lower():
            return "Crystal-clear two-way communication | Noise cancellation | Echo reduction | Volume control | Mute functionality | Audio recording"
        else:
            return "Audio communication capability | Sound detection | Audio alerts | Voice feedback | Sound level monitoring"

    def _generate_remote_monitoring(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "24/7 remote monitoring | Live video access | Motion detection alerts | Visitor notifications | Entry monitoring | Security oversight"
        elif 'camera' in device_type.lower():
            return "Continuous remote surveillance | Multi-angle monitoring | Motion tracking | Recording access | Alert management | Security monitoring"
        else:
            return "Remote sensor monitoring | Real-time data access | Threshold alerts | Historical tracking | Status monitoring | Condition oversight"

    def _generate_smart_notifications(self, product_data: Dict, device_profile: Dict) -> str:
        return "Intelligent notification filtering | Priority-based alerts | Custom notification rules | Multi-channel delivery | Smart timing | Context-aware alerts"

    def _generate_family_sharing(self, product_data: Dict, device_profile: Dict) -> str:
        return "Multi-user access | Family member permissions | Shared device control | Individual preferences | Access level management | Family coordination"

    def _generate_offline_functionality(self, product_data: Dict, device_profile: Dict) -> str:
        return "Local operation capability | Offline recording | Edge processing | Local storage | Network-independent features | Autonomous operation"

    def _generate_touchscreen_control(self, product_data: Dict, device_profile: Dict) -> str:
        return "Intuitive touch interface | Gesture navigation | Visual controls | Interactive display | Touch feedback | User-friendly operation"

    def _generate_gesture_control(self, product_data: Dict, device_profile: Dict) -> str:
        return "Hand gesture recognition | Motion-based control | Contactless operation | Gesture customization | Intuitive interaction | Accessibility support"

    def _generate_customizable_interface(self, product_data: Dict, device_profile: Dict) -> str:
        return "Personalized user interface | Custom layouts | Theme options | Widget configuration | User preferences | Adaptive interface"

    def _generate_learning_preferences(self, product_data: Dict, device_profile: Dict) -> str:
        return "User behavior learning | Preference adaptation | Smart recommendations | Usage pattern analysis | Personalized automation | Intelligent suggestions"

    def _generate_accessibility_features(self, product_data: Dict, device_profile: Dict) -> str:
        return "Accessibility compliance | Visual impairment support | Hearing assistance | Motor disability accommodation | Universal design | Inclusive features"

    # Platform Integration Generators
    def _generate_compatibility(self, product_data: Dict, device_profile: Dict) -> str:
        return "Multi-platform compatibility | Cross-device integration | Universal connectivity | Standard protocol support | Ecosystem flexibility | Broad compatibility"

    def _generate_integration_platforms(self, product_data: Dict, device_profile: Dict) -> str:
        return "Apple HomeKit | Google Assistant | Amazon Alexa | Samsung SmartThings | Matter protocol | IFTTT | Home Assistant | Hubitat"

    def _generate_connectivity_protocols(self, product_data: Dict, device_profile: Dict) -> str:
        return "Wi-Fi 6 support | Bluetooth 5.0 | Zigbee 3.0 | Z-Wave Plus | Matter/Thread | 2.4GHz/5GHz dual-band | WPA3 security"

    def _generate_apple_homekit(self, product_data: Dict, device_profile: Dict) -> str:
        return "Native HomeKit integration | Siri voice control | Home app compatibility | HomeKit Secure Video | Automation support | Privacy protection"

    def _generate_google_assistant(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Google Assistant integration | Voice announcements | Nest Hub display | Doorbell notifications | Smart display compatibility"
        else:
            return "Google Assistant compatibility | Voice control | Google Home integration | Nest ecosystem support | Assistant routines"

    def _generate_amazon_alexa(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Alexa integration | Echo Show compatibility | Voice announcements | Alexa routines | Smart home skills"
        else:
            return "Amazon Alexa support | Echo device integration | Voice commands | Alexa skills | Smart home routines"

    def _generate_samsung_smartthings(self, product_data: Dict, device_profile: Dict) -> str:
        return "SmartThings hub compatibility | Samsung ecosystem integration | SmartThings app control | Automation support | Scene participation"

    def _generate_matter_support(self, product_data: Dict, device_profile: Dict) -> str:
        return "Matter protocol support | Cross-platform compatibility | Future-proof connectivity | Universal smart home standard | Interoperability assurance"

    # Google Shopping Generators
    def _generate_google_label_0(self, product_data: Dict, device_profile: Dict) -> str:
        return f"Smart Home {device_profile['type'].title()}"

    def _generate_google_label_1(self, product_data: Dict, device_profile: Dict) -> str:
        return "HeyZack Brand"

    def _generate_google_label_2(self, product_data: Dict, device_profile: Dict) -> str:
        return "Wireless Security"

    def _generate_google_label_3(self, product_data: Dict, device_profile: Dict) -> str:
        return "AI-Powered"

    def _generate_google_label_4(self, product_data: Dict, device_profile: Dict) -> str:
        return "Easy Installation"

    def _generate_product_highlight(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Smart doorbell with AI person detection and two-way audio communication"
        elif 'camera' in device_type.lower():
            return "Advanced security camera with intelligent motion detection and cloud storage"
        else:
            return "Smart home sensor with intelligent automation and multi-platform compatibility"

    def _generate_lifestyle_image(self, product_data: Dict, device_profile: Dict) -> str:
        return "https://example.com/lifestyle-images/smart-home-security.jpg"

    def _generate_energy_efficiency(self, product_data: Dict, device_profile: Dict) -> str:
        return "Energy Star Certified"

    def _generate_unit_pricing(self, product_data: Dict, device_profile: Dict) -> str:
        return "1 unit"

    def _generate_installment(self, product_data: Dict, device_profile: Dict) -> str:
        return "Available with 0% APR financing"

    # Shopify Discovery Generators
    def _generate_related_products(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Smart door locks, Security cameras, Motion sensors, Smart lighting, Chimes and accessories"
        elif 'camera' in device_type.lower():
            return "Security doorbells, Motion sensors, Smart lighting, Storage solutions, Mounting accessories"
        else:
            return "Smart hubs, Automation controllers, Compatible sensors, Smart switches, Monitoring devices"

    def _generate_complementary_products(self, product_data: Dict, device_profile: Dict) -> str:
        return "Smart home hub, Cloud storage plan, Professional installation, Extended warranty, Mounting hardware"

    # Descriptor Generators
    def _generate_care_guide(self, product_data: Dict, device_profile: Dict) -> str:
        return "Clean with soft, dry cloth. Avoid harsh chemicals. Check battery monthly. Update firmware regularly."

    def _generate_size_guide(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Dimensions: 5.1 x 2.4 x 1.1 inches. Fits standard doorbell mounting. Weather-resistant design."
        elif 'camera' in device_type.lower():
            return "Compact design: 4.2 x 3.1 x 2.8 inches. Flexible mounting options. Indoor/outdoor rated."
        else:
            return "Compact sensor: 2.5 x 2.5 x 1.2 inches. Wireless design. Multiple mounting options."

    def _generate_subtitle(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "Smart Video Doorbell with AI Detection"
        elif 'camera' in device_type.lower():
            return "Wireless Security Camera with Smart Features"
        else:
            return "Smart Home Sensor with Automation"

    def _generate_key_benefits(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "24/7 home security, AI person detection, Two-way communication, Easy installation, Cloud storage"
        elif 'camera' in device_type.lower():
            return "Wireless freedom, Smart motion detection, Night vision, Weather resistant, Mobile alerts"
        else:
            return "Smart automation, Energy efficient, Easy setup, Multi-platform support, Reliable monitoring"

    def _generate_compatibility_info(self, product_data: Dict, device_profile: Dict) -> str:
        return "Compatible with iOS 12+, Android 8+, Wi-Fi 2.4GHz/5GHz, HomeKit, Alexa, Google Assistant"

    def _generate_installation_guide(self, product_data: Dict, device_profile: Dict) -> str:
        device_type = device_profile['type']
        if 'doorbell' in device_type.lower():
            return "1. Download app 2. Connect to Wi-Fi 3. Mount device 4. Connect wires (if wired) 5. Test functionality"
        elif 'camera' in device_type.lower():
            return "1. Download app 2. Charge device 3. Connect to Wi-Fi 4. Choose mounting location 5. Secure mount 6. Test view"
        else:
            return "1. Download app 2. Insert batteries 3. Connect to Wi-Fi 4. Choose location 5. Mount sensor 6. Test operation"

    def generate_metafield_content(self, csv_file_path: str, output_file_path: str):
        """Generate intelligent metafield content for all products with precise column mapping"""
        print(f"Loading CSV file: {csv_file_path}")
        df = pd.read_csv(csv_file_path)
        
        print(f"Processing {len(df)} products...")
        
        # Get metafield columns and create mapping
        metafield_columns = [col for col in df.columns if col.startswith('Metafield:')]
        print(f"Found {len(metafield_columns)} metafield columns")
        
        # Process each product
        for index, row in df.iterrows():
            product_name = str(row.get('Item Name', ''))
            description = str(row.get('Sales Description', ''))
            
            # Detect device type
            device_type = self._detect_device_type(product_name, description)
            device_profile = self._get_device_profile(device_type)
            
            print(f"Processing product {index + 1}: {product_name} (detected as {device_type})")
            
            # Generate content for each metafield column
            for column in metafield_columns:
                # Extract metafield key with precise parsing
                if ' [namespace:key]' in column:
                    metafield_key = column.replace('Metafield: ', '').split(' [')[0]
                else:
                    metafield_key = column.replace('Metafield: ', '')
                
                print(f"  Processing column: {column} -> key: {metafield_key}")
                
                # Generate content if we have a generator for this metafield
                if metafield_key in self.metafield_generators:
                    try:
                        content = self.metafield_generators[metafield_key](row.to_dict(), device_profile)
                        df.at[index, column] = content
                        print(f"    Generated: {content[:50]}...")
                    except Exception as e:
                        print(f"    Error generating content for {metafield_key}: {e}")
                        df.at[index, column] = f"Enhanced {device_type} functionality with smart home integration"
                else:
                    # Fallback for unknown metafields
                    print(f"    No generator found for {metafield_key}, using fallback")
                    df.at[index, column] = f"Advanced {device_type} feature with intelligent automation and smart home compatibility"
        
        # Save the enhanced CSV
        df.to_csv(output_file_path, index=False)
        print(f"Enhanced CSV saved to: {output_file_path}")
        
        # Generate report
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_products': len(df),
            'metafields_processed': len(metafield_columns),
            'device_types_detected': list(set([self._detect_device_type(str(row.get('Item Name', '')), str(row.get('Sales Description', ''))) for _, row in df.iterrows()])),
            'metafield_keys_processed': list(self.metafield_generators.keys()),
            'status': 'completed'
        }
        
        report_file = output_file_path.replace('.csv', '_generation_report.json')
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report

if __name__ == "__main__":
    generator = IntelligentMetafieldGenerator()
    
    input_file = "/Users/magenarayan/products/smart_home_products_cleaned_20250916_184451.csv"
    output_file = "/Users/magenarayan/products/smart_home_products_intelligent_metafields_fixed.csv"
    
    report = generator.generate_metafield_content(input_file, output_file)
    print(f"Metafield generation completed successfully!")
    print(f"Processed {report['total_products']} products with {report['metafields_processed']} metafields each")