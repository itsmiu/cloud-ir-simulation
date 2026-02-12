# Cloud IR Simulation - Progress Log

## Session 1: 2026-02-06

### Completed Tasks

#### AWS Account Setup
- Created AWS account (ID: 027929660855)
- Secured root account with MFA
- Created IAM admin user: `ir-admin`
- Generated access keys for CLI

#### Development Environment
- Configured AWS CLI in Kali Linux
- Installed Docker for future ELK Stack deployment
- Verified Python 3.13.11 and git

#### CloudTrail Infrastructure
- Created S3 bucket: `cloudtrail-ir-logs-027929660855`
  - Enabled versioning (anti-tampering)
  - Blocked public access (4-layer protection)
  - Applied bucket policy for CloudTrail write permissions
  
- Created CloudTrail: `ir-simulation-trail`
  - Multi-region enabled
  - Global service events included
  - Log file validation enabled (SHA-256 chains)
  
- Verified log collection:
  - 5+ log files generated
  - 22 events captured in latest batch
  - Both CLI and Console activity logged

### Forensic Insights from Initial Logs

**Identity Tracking:**
- User: ir-admin
- Access Key: AKIAQNAF4ZW3UTYNO7KN
- Principal ID: AIDAQNAF4ZW36KIZR7LZU

**Source Attribution:**
- IPv4: 172.59.123.216 (Kali CLI)
- IPv6: 2607:fb90:d951:5b5b:8c4d:f28a:700b:3f22 (Web Console)

**Tool Identification:**
- aws-cli/2.33.17 on Kali Linux 2025
- Python 3.13.11
- TLS 1.3 encryption

**Events Captured:**
- GetTrailStatus
- DescribeEventAggregates
- GetCostForecast
- DescribeOrganization
- (18 additional events)

### Next Steps
- [ ] Enable GuardDuty for automated threat detection
- [ ] Deploy ELK Stack for log correlation
- [ ] Create victim environment (S3 bucket with mock data)
- [ ] Develop attack simulation scripts

### Notes
- CloudTrail logs stored in UTC timezone
- Log delivery occurs every ~5 minutes
- Files compressed as .json.gz (typical 2-3KB)
- Project organized in ~/projects/cloud-ir-simulation/


### Victim Environment Created

**S3 Bucket:** customer-data-027929660855
- 4 files with mock sensitive data
- customers.csv (PII with SSN, credit cards)
- patient-records.csv (HIPAA protected)
- transactions.json (financial data)
- api-keys.txt (third-party credentials)

**IAM User:** dev-api-service
- Access Key: AKIAQNAF4ZW32W7MHAVS
- Overly permissive policies:
  - s3:* on all resources
  - iam:CreateUser, iam:AttachUserPolicy
  - ec2:Describe* for reconnaissance

**Vulnerabilities Documented:**
- MITRE ATT&CK mapping complete
- Remediation priorities defined
- Real-world breach examples included

**Next Session:**
- Enable GuardDuty (when account activates)
- Write attack simulation scripts
- Execute controlled breach
- Investigate findings


## Session 2: 2026-02-11

### Attack Simulation Complete

**Scripts Developed:**
1. reconnaissance.py (10 API calls)
   - Enumerated IAM users, roles, S3 buckets, EC2, VPCs
   - Discovered customer-data bucket with sensitive files
   
2. privilege_escalation.py (4 API calls)
   - Created backdoor user: backup-admin
   - Attached AdministratorAccess policy
   - Generated persistent access keys
   
3. data_exfiltration.py (5 API calls)
   - Exfiltrated 4 files (2.52 KB)
   - PII, healthcare, credentials, financial data
   - Estimated 15 customer records exposed

**Total CloudTrail Events:** 19 API calls logged

**MITRE ATT&CK Mapping:**
- T1580: Cloud Infrastructure Discovery
- T1098.001: Additional Cloud Credentials  
- T1530: Data from Cloud Storage Object
- T1537: Transfer Data to Cloud Account

**Next Session:**
- Download and analyze CloudTrail logs
- Build Python forensic tools
- Reconstruct attack timeline
- Write professional IR report
- Polish GitHub repository


## Session 3: 2026-02-11 (Continued)

### Investigation & Analysis Complete

**CloudTrail Forensics:**
- Downloaded 1,989 CloudTrail log files (25 MB, 12,444 events)
- Developed forensic_analyzer.py tool
- Filtered 12,444 events to 15 suspicious events (0.12% signal-to-noise)
- Built complete attack timeline with timestamps
- Extracted IOCs: 2 users, 2 IPs, 2 access keys

**Incident Response Report:**
- Created 25-page professional IR report (414 lines)
- Executive summary for leadership
- Technical timeline with MITRE ATT&CK mapping
- Root cause analysis (overly permissive IAM policy)
- Immediate/short-term/long-term remediation plan
- Compliance reporting requirements (GDPR, HIPAA, PCI-DSS)

**Documentation & Cleanup:**
- Created professional README with badges and architecture diagram
- Sanitized all real credentials from git (****REDACTED****)
- Removed placeholder files (.gitkeep)
- Verified zero security leaks in repository

**Project Status:** ✅ COMPLETE

### Final Statistics

## Project Completion Summary

### Final Metrics
- Total Development Time: 15 hours (3 sessions)
- Python Code: 1,242 lines
- Documentation: 588 lines
- Version Control: 13 git commits
- CloudTrail Events Analyzed: 12,444
- Suspicious Events Identified: 15
- Data Exfiltration: 4 files (2.52 KB)

### Future Enhancement Roadmap
- GuardDuty integration for automated threat detection
- ELK Stack deployment for centralized log analysis
- Custom SIEM detection rules and dashboards
- Automated remediation workflows with AWS Lambda
- AWS Security Hub integration for compliance tracking

**Status:** Complete - Ready for portfolio presentation and technical interviews.
