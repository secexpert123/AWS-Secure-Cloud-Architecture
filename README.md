# AWS Secure Cloud Architecture

EC2/S3 with SSH locked to my own IP, a non-public RDS MySQL database (app-sg → db-sg, verified with connection tests) and a serverless API (Lambda, API Gateway, DynamoDB).

A small company's IT, built in three steps. Each step gives the company less to look after, and each one has the evidence that it works and a note on what I would still change before real use.

> **How this was built:** AWS Academy Learner Lab (Cloud & ICT Engineering, Lernia), November to December 2026. The company and its data are fictional. Everything runs in `us-east-1` because the lab only allows that region. Limits are listed at the bottom.

## The three steps

| Step | What I built | Main security decision | Evidence |
| --- | --- | --- | --- |
| [1. One server](stage1-ec2-s3.md) | EC2 web server and two S3 buckets | SSH (port 22) only from my own IP, not the whole internet | [screenshots and SSH log](stage1-ec2-s3.md) |
| [2. Managed database](stage2-rds.md) | EC2 app server and RDS MySQL | The database accepts connections only from the app server's security group | [tests from my PC and from EC2](stage2-rds.md) |
| [3. Serverless API](stage3-serverless.md) | API Gateway, Lambda, DynamoDB, CloudWatch | No server to patch; throttling on the API; errors found in logs | [cold start, error and throttling tests](stage3-serverless.md) |

## Results I measured

| What | Result |
| --- | --- |
| Connection time from Sweden | 136 ms to N. Virginia, 33 ms to Stockholm (median of 5) |
| SSH log, before I limited port 22 | One outside scanner opened port 22 and closed it again within a few hours of the server starting |
| Database reachable from my PC? | No. DNS gives a private address and TCP 3306 times out |
| Database reachable from the app server? | Yes. A wrong password gives `Access denied`, so the network path is open and only the login fails |
| Second app server added to the same security group | Connected to the database without changing any database rule |
| Lambda cold start (GET /arenden) | 505.92 ms init + 293.93 ms run, against 34.69 ms for a warm call (medians), about 23 times slower |
| Throttling (burst 2, rate 1), 20 quick calls | 4 × `200`, 16 × `429` |
| Broken table name | Client sees a generic `500`; the log shows `ResourceNotFoundException` |

## What I would change before real use

1. **Stage 3 API has no login.** Add a JWT authorizer (for example Cognito) so only the company's app can call it.
2. **Replace the lab's broad `LabRole`** with a role that allows only `PutItem` and `Scan` on one table, and log writing.
3. **Put the database in private subnets.** In the default VPC it sits in a public subnet and is protected by two controls (no public IP, and the security group). Private subnets add a third.
4. **Turn on TLS to the database.** `\s` in the MySQL client showed `SSL: Not in use`.
5. **Multi-AZ and secrets in Secrets Manager** instead of a single-AZ database and a typed password.
6. **Choose Stockholm (`eu-north-1`)** for a real Swedish customer: lower latency and the data stays in the EU.

Details and the reasoning are in [docs/security-review.md](security-review.md), [docs/cost-and-region.md](cost-and-region.md) and [docs/decisions.md](decisions.md).

## Limits

- Built in Learner Lab, which restricts roles, regions and services.
- The Lambda function code was supplied by the course. My work is the build, the tests, the measurements, the diagrams and the security reasoning.
- The API in step 3 is open (no authorizer). Throttling limits abuse but does not identify the caller.
- Not tested: Multi-AZ failover, restoring a backup, TLS enforcement.
- No customer or personal data was used. Account IDs, my IP address and database endpoint are blacked out in the screenshots.

## Repository layout

All files are in one folder so the screenshots open directly.

```
stage1-ec2-s3.md        Step 1: EC2 + S3, SSH from my IP     (screenshots s1-*.png)
stage2-rds.md           Step 2: RDS MySQL, app-sg to db-sg   (screenshots s2-*.png)
stage3-serverless.md    Step 3: API Gateway, Lambda, DynamoDB (screenshots s3-*.png, lambda_function.py)
security-review.md      Security review
cost-and-region.md      Cost and region
decisions.md            Decisions
```

## Next

- Step 4: rebuild the step 3 stack with CloudFormation (one command to create, one to delete), then a deploy pipeline.

Built by Amrita Singh.
