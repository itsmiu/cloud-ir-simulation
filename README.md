# Cloud-Native Incident Response Simulation

## Project Overview
End-to-end AWS security incident simulation demonstrating professional SOC incident response methodology aligned with NIST SP 800-61.

## Scenario
Simulated credential compromise leading to:
- Initial access via leaked AWS access key
- Reconnaissance (S3/IAM enumeration)
- Privilege escalation (IAM user creation)
- Data exfiltration (S3 GetObject operations)
- Persistence (backdoor IAM user)

## Infrastructure
- **CloudTrail**: Forensic logging (all API calls)
- **GuardDuty**: Automated threat detection
- **S3**: Log storage and simulated data
- **ELK Stack**: Log correlation and analysis
- **Custom Tools**: Python forensic scripts

## Project Structure
```
cloud-ir-simulation/
├── evidence/            # CloudTrail logs, forensic artifacts
├── scripts/             # Python IR automation tools
├── attack-simulation/   # Controlled breach scripts
├── detection/           # SIEM rules, dashboards
└── docs/                # IR reports, playbooks
```

## Progress Tracking

### Phase 1: Infrastructure Setup ✅
- [x] AWS account created and secured
- [x] CloudTrail enabled with log validation
- [x] S3 bucket configured for log storage
- [x] Verified log collection (22+ events captured)
- [ ] GuardDuty enabled
- [ ] ELK Stack deployed

### Phase 2: Attack Simulation
- [ ] Victim environment created (S3 bucket, IAM user)
- [ ] Attack scripts developed
- [ ] Controlled breach executed
- [ ] Evidence generated

### Phase 3: Detection & Analysis
- [ ] Timeline reconstruction
- [ ] IOC extraction
- [ ] Root cause analysis
- [ ] Attack chain mapping (MITRE ATT&CK)

### Phase 4: Response & Documentation
- [ ] Containment automation
- [ ] Eradication procedures
- [ ] Recovery validation
- [ ] Professional IR report

## Key Learning Objectives
1. Cloud forensic log analysis (CloudTrail interpretation)
2. Structured incident response (NIST framework)
3. Automation development (Python forensic tools)
4. Professional documentation (executive + technical)

## Environment Details
- **AWS Account ID**: 027929660855
- **Primary Region**: us-east-1
- **CloudTrail**: ir-simulation-trail
- **S3 Bucket**: cloudtrail-ir-logs-027929660855

## Timeline
- **Start Date**: 2026-02-06
- **Target Completion**: 3 weeks
- **Current Phase**: Infrastructure Setup

---
*This is a controlled security research project conducted in an isolated AWS account for educational purposes.*
