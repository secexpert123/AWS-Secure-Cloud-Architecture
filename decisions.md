# Decisions

Short notes: the decision, why, and what it costs or makes harder.

## 1. SSH only from my own IP
- **Why:** Port 22 open to the whole internet invites scanners and password guessing. One outside scanner touched my server within hours.
- **Cost:** The rule must be updated when my IP changes. For a team, a VPN or Session Manager is better.

## 2. Security group as the database source, not an IP address
- **Why:** An IP points at one machine and can change. A security group covers every resource that carries it. A second app server connected without any change to `db-sg`.
- **Cost:** The security group must be kept tidy: anything added to `app-sg` gets database access.

## 3. Public access off and a security group rule, as two separate controls
- **Why:** If one is changed by mistake, the database is still not open to the internet.
- **Cost:** The database sits in a public subnet in the default VPC, so the network layout is not a third control. Private subnets would be.

## 4. Serverless for the fault-report API
- **Why:** The IT manager does not want another server to patch, and traffic is low and uneven.
- **Cost:** Cold starts (about 800 ms on the first call after a pause), less control over the runtime, and the security moves to IAM and API settings.

## 5. Stockholm for a real Swedish customer
- **Why:** 33 ms against 136 ms, and the data stays in the EU.
- **Cost:** About 4% higher EC2 price, under 1% for RDS.
