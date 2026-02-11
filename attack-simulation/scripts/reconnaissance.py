#!/usr/bin/env python3
"""
Reconnaissance Script - Phase 1 of Simulated Attack
---------------------------------------------------
Simulates attacker enumerating AWS resources after credential compromise.

MITRE ATT&CK:
- T1580: Cloud Infrastructure Discovery
- T1087: Account Discovery

Author: Imam (IR Simulation Project)
Date: 2026-02-10
"""

import boto3
import json
from datetime import datetime
from botocore.exceptions import ClientError
import time

class AttackerReconnaissance:
    def __init__(self, access_key, secret_key, region='us-east-1'):
        """Initialize attacker session with compromised credentials."""
        self.session = boto3.Session(
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        self.region = region
        self.discoveries = []
        
    def log_action(self, action, details, success=True):
        """Log attacker actions for later analysis."""
        entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'action': action,
            'success': success,
            'details': details
        }
        self.discoveries.append(entry)
        
        status = "✓" if success else "✗"
        print(f"[{status}] {action}: {details}")
        
    def phase1_identity_discovery(self):
        """Discover what identity we're operating as."""
        print("\n" + "="*60)
        print("PHASE 1: Identity Discovery")
        print("="*60)
        
        try:
            sts = self.session.client('sts')
            identity = sts.get_caller_identity()
            
            self.log_action(
                'GetCallerIdentity',
                f"Operating as: {identity['Arn']}"
            )
            
            # Store for later use
            self.account_id = identity['Account']
            self.user_arn = identity['Arn']
            
        except ClientError as e:
            self.log_action('GetCallerIdentity', str(e), success=False)
            
        time.sleep(2)  # Realistic delay between actions
        
    def phase2_iam_enumeration(self):
        """Enumerate IAM users and roles."""
        print("\n" + "="*60)
        print("PHASE 2: IAM Enumeration")
        print("="*60)
        
        iam = self.session.client('iam')
        
        # List all users
        try:
            users = iam.list_users()
            user_count = len(users['Users'])
            self.log_action(
                'ListUsers',
                f"Found {user_count} IAM users in account"
            )
            
            # Log user details
            for user in users['Users'][:5]:  # First 5 users
                print(f"    - {user['UserName']} (Created: {user['CreateDate']})")
                
        except ClientError as e:
            self.log_action('ListUsers', str(e), success=False)
            
        time.sleep(2)
        
        # List roles
        try:
            roles = iam.list_roles()
            role_count = len(roles['Roles'])
            self.log_action(
                'ListRoles',
                f"Found {role_count} IAM roles in account"
            )
            
        except ClientError as e:
            self.log_action('ListRoles', str(e), success=False)
            
        time.sleep(2)
        
        # Check our own permissions
        try:
            user_name = self.user_arn.split('/')[-1]
            attached_policies = iam.list_attached_user_policies(UserName=user_name)
            
            self.log_action(
                'ListAttachedUserPolicies',
                f"Found {len(attached_policies['AttachedPolicies'])} attached policies"
            )
            
            for policy in attached_policies['AttachedPolicies']:
                print(f"    - {policy['PolicyName']}")
                
        except ClientError as e:
            self.log_action('ListAttachedUserPolicies', str(e), success=False)
            
        time.sleep(2)
        
    def phase3_s3_enumeration(self):
        """Enumerate S3 buckets - primary target for data theft."""
        print("\n" + "="*60)
        print("PHASE 3: S3 Bucket Discovery")
        print("="*60)
        
        s3 = self.session.client('s3')
        
        try:
            buckets = s3.list_buckets()
            bucket_count = len(buckets['Buckets'])
            
            self.log_action(
                'ListBuckets',
                f"Found {bucket_count} S3 buckets"
            )
            
            # Store bucket names for later exfiltration
            self.discovered_buckets = []
            
            for bucket in buckets['Buckets']:
                bucket_name = bucket['Name']
                print(f"\n  📦 Bucket: {bucket_name}")
                self.discovered_buckets.append(bucket_name)
                
                # Try to list objects in each bucket
                try:
                    objects = s3.list_objects_v2(
                        Bucket=bucket_name,
                        MaxKeys=10  # Just peek at first 10 objects
                    )
                    
                    if 'Contents' in objects:
                        object_count = len(objects['Contents'])
                        self.log_action(
                            'ListObjectsV2',
                            f"Bucket '{bucket_name}': {object_count} objects accessible"
                        )
                        
                        # List first few files
                        for obj in objects['Contents'][:3]:
                            print(f"      - {obj['Key']} ({obj['Size']} bytes)")
                    else:
                        print(f"      (Empty bucket)")
                        
                except ClientError as e:
                    error_code = e.response['Error']['Code']
                    if error_code == 'AccessDenied':
                        print(f"      ✗ Access Denied")
                    else:
                        print(f"      ✗ Error: {error_code}")
                        
                time.sleep(1)
                
        except ClientError as e:
            self.log_action('ListBuckets', str(e), success=False)
            
    def phase4_ec2_enumeration(self):
        """Check for EC2 instances and network resources."""
        print("\n" + "="*60)
        print("PHASE 4: EC2 & Network Discovery")
        print("="*60)
        
        ec2 = self.session.client('ec2')
        
        # List instances
        try:
            instances = ec2.describe_instances()
            instance_count = sum(
                len(reservation['Instances']) 
                for reservation in instances['Reservations']
            )
            
            self.log_action(
                'DescribeInstances',
                f"Found {instance_count} EC2 instances"
            )
            
        except ClientError as e:
            self.log_action('DescribeInstances', str(e), success=False)
            
        time.sleep(2)
        
        # List VPCs
        try:
            vpcs = ec2.describe_vpcs()
            vpc_count = len(vpcs['Vpcs'])
            
            self.log_action(
                'DescribeVpcs',
                f"Found {vpc_count} VPCs"
            )
            
        except ClientError as e:
            self.log_action('DescribeVpcs', str(e), success=False)
            
        time.sleep(2)
        
        # List security groups
        try:
            sgs = ec2.describe_security_groups()
            sg_count = len(sgs['SecurityGroups'])
            
            self.log_action(
                'DescribeSecurityGroups',
                f"Found {sg_count} security groups"
            )
            
        except ClientError as e:
            self.log_action('DescribeSecurityGroups', str(e), success=False)
            
    def save_reconnaissance_report(self):
        """Save findings to file for next attack phase."""
        report = {
            'reconnaissance_timestamp': datetime.utcnow().isoformat() + 'Z',
            'compromised_identity': self.user_arn,
            'account_id': self.account_id,
            'total_actions': len(self.discoveries),
            'discovered_buckets': getattr(self, 'discovered_buckets', []),
            'actions': self.discoveries
        }
        
        output_file = 'attack-simulation/reconnaissance-report.json'
        with open(output_file, 'w') as f:
            json.dump(report, indent=2, fp=f)
            
        print("\n" + "="*60)
        print(f"✓ Reconnaissance complete!")
        print(f"✓ Report saved to: {output_file}")
        print(f"✓ Total API calls made: {len(self.discoveries)}")
        print(f"✓ Buckets discovered: {len(getattr(self, 'discovered_buckets', []))}")
        print("="*60)
        
def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║         SIMULATED ATTACK - RECONNAISSANCE PHASE            ║
    ║                                                            ║
    ║  This script simulates an attacker who has obtained       ║
    ║  compromised AWS credentials and is discovering what      ║
    ║  resources they have access to.                           ║
    ║                                                            ║
    ║  All activity is logged to CloudTrail for IR analysis.    ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Load compromised credentials
    print("[*] Loading compromised credentials...")
    
    # Read from credentials file
    creds = {}
    with open('attack-simulation/compromised-credentials.txt', 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                creds[key] = value
                
    access_key = creds['AWS_ACCESS_KEY_ID']
    secret_key = creds['AWS_SECRET_ACCESS_KEY']
    
    print(f"[*] Using access key: {access_key[:10]}...")
    print("[*] Beginning reconnaissance...\n")
    
    # Initialize attacker
    attacker = AttackerReconnaissance(access_key, secret_key)
    
    # Execute reconnaissance phases
    try:
        attacker.phase1_identity_discovery()
        attacker.phase2_iam_enumeration()
        attacker.phase3_s3_enumeration()
        attacker.phase4_ec2_enumeration()
        
        # Save report
        attacker.save_reconnaissance_report()
        
    except KeyboardInterrupt:
        print("\n[!] Reconnaissance interrupted by user")
    except Exception as e:
        print(f"\n[!] Error during reconnaissance: {e}")
        
if __name__ == "__main__":
    main()
