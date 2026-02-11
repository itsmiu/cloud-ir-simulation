#!/usr/bin/env python3
"""
CloudTrail Forensic Analyzer
-----------------------------
Filters 12,000+ CloudTrail events to find the attack needle in the haystack.

NOTE: For public portfolio version, actual access keys have been redacted.
In production, keys would be loaded from secure configuration.

Author: Imam (IR Investigation)
Date: 2026-02-11
"""

import json
import glob
from datetime import datetime
from collections import defaultdict

class ForensicAnalyzer:
    def __init__(self, logs_directory):
        self.logs_dir = logs_directory
        self.all_events = []
        self.suspicious_events = []
        
        # NOTE: Access keys redacted for public portfolio version
        # In real investigation, these would be loaded from secure config
        self.compromised_key = "AKIAQNAF4ZW3****REDACTED****"
        self.backdoor_key = "AKIAQNAF4ZW3****REDACTED****"
        
        # Suspicious event types (attack indicators)
        self.suspicious_actions = {
            'GetCallerIdentity',
            'ListUsers', 'ListRoles', 'GetUser',
            'ListBuckets', 'ListObjectsV2', 'GetObject',
            'CreateUser', 'DeleteUser',
            'AttachUserPolicy', 'DetachUserPolicy', 'PutUserPolicy',
            'CreateAccessKey', 'DeleteAccessKey',
            'DescribeInstances', 'DescribeVpcs', 'DescribeSecurityGroups'
        }
        
    def load_all_logs(self):
        """Load all CloudTrail JSON files."""
        print("[*] Loading CloudTrail logs...")
        
        log_files = glob.glob(f"{self.logs_dir}/**/*.json", recursive=True)
        print(f"[*] Found {len(log_files)} log files")
        
        for log_file in log_files:
            try:
                with open(log_file, 'r') as f:
                    data = json.load(f)
                    if 'Records' in data:
                        self.all_events.extend(data['Records'])
            except Exception as e:
                print(f"[!] Error reading {log_file}: {e}")
                
        print(f"[✓] Loaded {len(self.all_events)} total events")
        
    def filter_suspicious_events(self):
        """Filter to find attack-related events."""
        print("\n[*] Filtering for suspicious activity...")
        
        for event in self.all_events:
            # Filter criteria
            is_suspicious = False
            reason = []
            
            # Check 1: Compromised access key used?
            user_identity = event.get('userIdentity', {})
            access_key = user_identity.get('accessKeyId', '')
            
            # For portfolio demo, match on key prefix pattern
            if 'AKIAQNAF4ZW3' in access_key:
                is_suspicious = True
                reason.append("Suspicious access key pattern")
                
            # Check 2: Suspicious action?
            event_name = event.get('eventName', '')
            if event_name in self.suspicious_actions:
                # Only flag if from compromised accounts
                user_name = user_identity.get('userName', '')
                if user_name in ['dev-api-service', 'backup-admin']:
                    is_suspicious = True
                    reason.append(f"Suspicious action: {event_name}")
                    
            # Check 3: Critical IAM changes
            if event_name in ['CreateUser', 'AttachUserPolicy', 'CreateAccessKey']:
                is_suspicious = True
                reason.append(f"CRITICAL: {event_name}")
                
            if is_suspicious:
                event['_analysis'] = {
                    'reasons': reason,
                    'severity': 'CRITICAL' if 'CRITICAL' in ' '.join(reason) else 'HIGH'
                }
                self.suspicious_events.append(event)
                
        print(f"[✓] Found {len(self.suspicious_events)} suspicious events")
        
    def build_attack_timeline(self):
        """Create chronological timeline of attack."""
        print("\n" + "="*80)
        print("ATTACK TIMELINE")
        print("="*80)
        
        # Sort by time
        timeline = sorted(self.suspicious_events, key=lambda x: x['eventTime'])
        
        for i, event in enumerate(timeline, 1):
            event_time = event['eventTime']
            event_name = event['eventName']
            user_identity = event.get('userIdentity', {})
            user_name = user_identity.get('userName', 'UNKNOWN')
            source_ip = event.get('sourceIPAddress', 'UNKNOWN')
            
            severity = event.get('_analysis', {}).get('severity', 'INFO')
            marker = "🚨" if severity == "CRITICAL" else "⚠️"
            
            print(f"\n{marker} Event #{i}: {event_name}")
            print(f"   Time: {event_time}")
            print(f"   User: {user_name}")
            print(f"   Source IP: {source_ip}")
            
            # Show request parameters for critical events
            if event_name in ['CreateUser', 'AttachUserPolicy', 'GetObject']:
                req_params = event.get('requestParameters', {})
                if req_params:
                    print(f"   Details: {json.dumps(req_params, indent=6)}")
                    
        print("\n" + "="*80)
        
    def generate_ioc_list(self):
        """Extract Indicators of Compromise."""
        print("\n" + "="*80)
        print("INDICATORS OF COMPROMISE (IOCs)")
        print("="*80)
        
        iocs = {
            'compromised_users': set(),
            'source_ips': set(),
            'access_keys': set(),
            'created_users': set(),
            'accessed_buckets': set(),
            'stolen_files': set()
        }
        
        for event in self.suspicious_events:
            user_identity = event.get('userIdentity', {})
            
            # User names
            user_name = user_identity.get('userName')
            if user_name:
                iocs['compromised_users'].add(user_name)
                
            # Source IPs
            source_ip = event.get('sourceIPAddress')
            if source_ip and not source_ip.endswith('.amazonaws.com'):
                iocs['source_ips'].add(source_ip)
                
            # Access keys
            access_key = user_identity.get('accessKeyId')
            if access_key:
                iocs['access_keys'].add(access_key)
                
            # Created users
            if event['eventName'] == 'CreateUser':
                params = event.get('requestParameters')
                if params:
                    created_user = params.get('userName')
                    if created_user:
                        iocs['created_users'].add(created_user)
                    
            # Accessed buckets/files
            if event['eventName'] in ['ListObjectsV2', 'GetObject']:
                params = event.get('requestParameters')
                if params:
                    bucket = params.get('bucketName')
                    key = params.get('key')
                    if bucket:
                        iocs['accessed_buckets'].add(bucket)
                    if key:
                        iocs['stolen_files'].add(key)
                    
        # Print IOCs
        print("\n📌 Compromised IAM Users:")
        for user in sorted(iocs['compromised_users']):
            print(f"   - {user}")
            
        print("\n📌 Attacker Source IPs:")
        for ip in sorted(iocs['source_ips']):
            print(f"   - {ip}")
            
        print("\n📌 Compromised Access Keys:")
        for key in sorted(iocs['access_keys']):
            # Redact keys in output for portfolio version
            redacted = key[:16] + "****REDACTED****" if len(key) > 16 else key
            print(f"   - {redacted}")
            
        print("\n📌 Backdoor Users Created:")
        for user in sorted(iocs['created_users']):
            print(f"   - {user} ⚠️  DELETE IMMEDIATELY")
            
        print("\n📌 Accessed Buckets:")
        for bucket in sorted(iocs['accessed_buckets']):
            print(f"   - {bucket}")
            
        print("\n📌 Exfiltrated Files:")
        for file in sorted(iocs['stolen_files']):
            print(f"   - {file}")
            
        print("\n" + "="*80)
        
        return iocs
        
    def save_investigation_report(self, iocs):
        """Save detailed investigation findings."""
        
        # Redact access keys in IOCs before saving
        redacted_keys = []
        for key in iocs['access_keys']:
            redacted = key[:16] + "****REDACTED****" if len(key) > 16 else key
            redacted_keys.append(redacted)
            
        report = {
            'investigation_timestamp': datetime.now().isoformat(),
            'total_events_analyzed': len(self.all_events),
            'suspicious_events_found': len(self.suspicious_events),
            'note': 'Access keys redacted for public portfolio version',
            'indicators_of_compromise': {
                'compromised_users': list(iocs['compromised_users']),
                'source_ips': list(iocs['source_ips']),
                'access_keys': redacted_keys,
                'created_users': list(iocs['created_users']),
                'accessed_buckets': list(iocs['accessed_buckets']),
                'stolen_files': list(iocs['stolen_files'])
            },
            'suspicious_events': self.suspicious_events[:50]  # First 50 events
        }
        
        output_file = 'evidence/investigation-report.json'
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
            
        print(f"\n[✓] Investigation report saved: {output_file}")
        
def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║            CLOUDTRAIL FORENSIC ANALYSIS                    ║
    ║                                                            ║
    ║  Analyzing 12,000+ CloudTrail events to identify the      ║
    ║  attack pattern and extract indicators of compromise.     ║
    ║                                                            ║
    ║  NOTE: Access keys redacted for public portfolio version  ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    analyzer = ForensicAnalyzer('evidence/cloudtrail-logs/raw')
    
    # Load all logs
    analyzer.load_all_logs()
    
    # Filter suspicious events
    analyzer.filter_suspicious_events()
    
    # Build timeline
    analyzer.build_attack_timeline()
    
    # Extract IOCs
    iocs = analyzer.generate_ioc_list()
    
    # Save report
    analyzer.save_investigation_report(iocs)
    
    print("\n[*] Forensic analysis complete!")
    print("[*] For actual investigation, load real IOCs from secure configuration")
    
if __name__ == "__main__":
    main()
