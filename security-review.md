# Security review

For each threat: what stops it today, what is left, and the status. "Fixed" means a control exists and I tested it. "Open" means I know about it and have not fixed it.

## Step 1: EC2 and S3

| Threat | Control today | Status |
| --- | --- | --- |
| Anyone guessing SSH logins | SSH (22) allowed only from my own IP. The log showed an outside scanner touching port 22 within hours | Fixed |
| Admin locked out when my IP changes | Rule must be updated by hand. Alternatives: VPN or Session Manager | Accepted for the lab |
| Public website bucket | Intended: it holds only public web content. Read-only policy, no write or delete | Accepted |
| Private files shared by link | Presigned URL that expires; without it `AccessDenied` | Fixed |

## Step 2: RDS MySQL

| Threat | Control today | Status |
| --- | --- | --- |
| Internet to database | No public IP, and `db-sg` allows only `app-sg`. Tested from my PC (times out) and from EC2 (works) | Fixed, two controls |
| Database in a public subnet | Route table has a route to the Internet Gateway. Not fixed in the lab | Open |
| Compromised app server reaches the database | `app-sg` is the only source, so a compromised app host has access. Mitigation: least-privilege `app_user` | Partly fixed |
| Traffic readable on the network | TLS not in use (`SSL: Not in use`) | Open |
| Shared admin password | Per-person or per-service accounts shown with `app_user`; Secrets Manager or IAM authentication not built | Open |
| Zone failure or accidental deletion | Single-AZ, no deletion protection | Open |

## Step 3: Serverless API

| Threat | Control today | Status |
| --- | --- | --- |
| Too many calls, cost, database load | Throttling burst 2 / rate 1. Test: 4 × 200, 16 × 429 | Fixed |
| Anyone can call the API | Authorization `NONE`. Needs a JWT authorizer (Cognito) | Open |
| Lambda has more rights than needed | Uses the lab's `LabRole`. Needs a role with `PutItem` and `Scan` on one table plus log writing | Open |
| Error details leak to the client | Client gets a generic `500`; detail only in CloudWatch Logs | Fixed |
| Nobody notices failures | Logs checked during a deliberate failure; alarm designed (`Errors >= 1`, SNS email), not built | Open |
| Bad input | Missing field and invalid JSON return `400`. No length or character limits | Partly fixed |
| Personal data and GDPR | No real data used. For a real customer: Stockholm region, retention rule, short privacy text | Not applicable in the lab |

## Out of scope in the lab

AWS WAF, backups and point-in-time recovery for DynamoDB, separate accounts per environment, CloudTrail review.
