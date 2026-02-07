# Victim Environment Vulnerabilities

## Overview
This environment contains intentional security misconfigurations that mirror real-world breaches.

## Vulnerability 1: Overly Permissive IAM Policy

**Resource:** IAM User `dev-api-service`

**Issue:** Policy grants `s3:*` on all buckets
```json
{
  "Action": ["s3:*"],
  "Resource": "*"
}
```

**Risk:** 
- User can read/write/delete ANY S3 bucket in account
- No least-privilege principle
- Single compromised key = full S3 access

**Real-world example:** Capital One breach 2019
- Misconfigured IAM role with excessive S3 permissions
- 100 million customer records stolen

**Fix:**
```json
{
  "Action": ["s3:GetObject", "s3:PutObject"],
  "Resource": "arn:aws:s3:::specific-bucket-only/*"
}
```

---

## Vulnerability 2: Dangerous IAM Permissions

**Issue:** User can create other users and attach policies
```json
{
  "Action": [
    "iam:CreateUser",
    "iam:AttachUserPolicy"
  ]
}
```

**Attack scenario:**
1. Attacker compromises dev-api-service key
2. Creates new user backup-admin
3. Attaches AdministratorAccess policy
4. Now has permanent admin access - persistence achieved

**Real-world example:** Uber breach 2016
- Attackers used stolen keys to escalate privileges
- Created backdoor accounts

**Fix:** Remove IAM write permissions from service accounts

---

## Vulnerability 3: Sensitive Data Not Encrypted

**Issue:** Files in S3 bucket not encrypted at rest

**Files at risk:**
- customers.csv - PII with SSN and credit cards
- patient-records.csv - HIPAA protected
- api-keys.txt - Third-party credentials
- transactions.json - Financial data

**Compliance violations:**
- GDPR Article 32 - encryption requirement
- HIPAA Security Rule - encryption standard
- PCI-DSS Requirement 3.4 - cardholder data

**Fix:**
```bash
aws s3api put-bucket-encryption \
    --bucket customer-data-xxx \
    --server-side-encryption-configuration \
    '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
```

---

## Vulnerability 4: No CloudTrail Monitoring Alert

**Issue:** No automated alerting on suspicious activity

**What is missing:**
- GuardDuty findings not sent to security team
- No SNS notifications on high-severity alerts
- No SIEM integration

**Result:** Breach could go undetected for days or weeks

**Fix:** Configure EventBridge rule to alert on GuardDuty HIGH findings

---

## Attack Chain Enabled by These Vulnerabilities
```
[Credentials Leak]
     ↓
[Initial Access: Use leaked keys]
     ↓
[Discovery: Enumerate S3 buckets via overly broad permissions]
     ↓
[Privilege Escalation: Create backup-admin user with IAM permissions]
     ↓
[Data Exfiltration: Download sensitive files from unencrypted bucket]
     ↓
[Persistence: Backdoor user remains after initial key is revoked]
```

This mirrors real APT Advanced Persistent Threat tactics.

---

## MITRE ATT&CK Mapping

| Tactic | Technique | Enabled By |
|--------|-----------|------------|
| Initial Access | T1078.004 Valid Cloud Accounts | Leaked credentials |
| Discovery | T1580 Cloud Infrastructure Discovery | s3:* + ec2:Describe* |
| Privilege Escalation | T1098.001 Additional Cloud Credentials | iam:CreateUser |
| Collection | T1530 Data from Cloud Storage | s3:GetObject on all buckets |
| Exfiltration | T1537 Transfer Data to Cloud Account | No egress controls |

---

## Remediation Priority

**Critical - Fix Immediately:**
1. Remove s3:* permission - replace with specific bucket access
2. Remove IAM write permissions from service account
3. Enable S3 encryption

**High - Fix This Week:**
4. Implement GuardDuty alerting
5. Rotate all access keys
6. Enable S3 access logging

**Medium - Fix This Month:**
7. Implement least-privilege review process
8. Deploy AWS Config rules for compliance
9. Set up automated remediation with Lambda
