# Cost and region

Prices were looked up in the AWS Pricing Calculator on 30 November 2026 (RDS) and from the EC2 on-demand price list during step 1. They are estimates, not a bill. The lab runs in `us-east-1` because Learner Lab only allows that region.

## Region: Virginia or Stockholm?

| | us-east-1 (N. Virginia) | eu-north-1 (Stockholm) |
| --- | --- | --- |
| Connect time from my PC (median of 5) | 0.136 s | 0.033 s |
| Same, for 40 requests (rough) | about 5.4 s | about 1.3 s |
| EC2 `t3.micro`, Linux, on-demand | about 0.0104 USD/hour | about 0.0108 USD/hour (4% higher) |
| RDS MySQL `db.t3.micro`, Single-AZ, 20 GB gp2 | 14.71 USD/month | 14.81 USD/month |
| Where the data is stored | USA | EU |

The 40-request figure is a rough estimate: browsers reuse connections and load several things at once. The difference still shows clearly.

**Choice for a Swedish customer: Stockholm.** Lower response time, the data stays in the EU (GDPR), and the price difference is under 1% for RDS and about 4% for EC2.

## RDS options

| Option | Cost effect |
| --- | --- |
| Single-AZ (what I built) | Baseline |
| Multi-AZ | Roughly double the instance cost, in return for automatic failover |
| Storage | Billed per GB per month even when the database is empty |

## EC2 or serverless for the API

| | EC2 | Lambda + API Gateway + DynamoDB |
| --- | --- | --- |
| How it is billed | Every hour the instance runs | Per call, nothing when idle |
| At 300 calls a day | 720 hours a month, always on | About 9,000 calls a month |
| Who patches the operating system | Me | AWS |
| What happens on restart | The API is down | No server to restart |

For this traffic the price difference is small. The deciding factor is the operations work, not the bill.
