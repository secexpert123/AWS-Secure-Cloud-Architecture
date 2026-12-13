# Step 3: Serverless API (API Gateway + Lambda + DynamoDB)

The company's property caretakers phoned in fault reports (broken locks, leaking taps) and someone typed them into a spreadsheet. Now a mobile app should send them to an API and the office should read them. Traffic is low and uneven (a few hundred calls on a normal day, almost none at night), and the IT manager does not want another server to patch.

```mermaid
flowchart LR
  C["Client (mobile app)"] -->|"HTTPS"| GW["API Gateway HTTP API, throttling burst 2 / rate 1"]
  GW -->|"POST /arenden, GET /arenden"| L["Lambda felanmalan-api"]
  L -->|"PutItem, Scan"| D[("DynamoDB felanmalningar, on-demand")]
  L -->|"logs"| CW["CloudWatch Logs"]
  R["IAM role LabRole"] -.->|"permissions"| L
```

Original as-built diagram (Swedish labels): [s3-as-built-original-sv.png](s3-as-built-original-sv.png)

## What I built

| Part | Detail |
| --- | --- |
| DynamoDB | Table `felanmalningar`, partition key `id` (string), on-demand capacity |
| Lambda | `felanmalan-api`, Python, table name from the `TABLE_NAME` environment variable. Code in [lambda_function.py](lambda_function.py) (supplied by the course) |
| API Gateway | HTTP API, routes `POST /arenden` and `GET /arenden` to the same Lambda, stage `$default` |
| Permissions | The lab's `LabRole` (own roles cannot be created in Learner Lab) |

No VPC, subnets or security groups: these are AWS-managed services outside my VPC. Security comes from IAM and the API settings instead.

## Tests and what they showed

| Test | Result |
| --- | --- |
| `POST /arenden` with a valid report | `201` and the saved report ([screenshot](s3-2-post-201-get-200.png)) |
| `GET /arenden` | `200` and the list ([screenshot](s3-2-post-201-get-200.png)); the item is in DynamoDB ([screenshot](s3-3-dynamodb-item.png)) |
| `POST` without `beskrivning` | `400` |
| `POST` with invalid JSON | `400` |
| `DELETE /arenden` | `404` straight from API Gateway. No route matches, so Lambda never runs (I checked that no new log line appeared) ([screenshot](s3-4-error-cases-400-400-404.png)) |

### Cold start

A cold start is the extra time Lambda needs to start a new environment before the first call.

| | Init Duration | Duration |
| --- | --- | --- |
| With cold start (median of 4) | 505.92 ms | 293.93 ms |
| Warm call (median of 9) | none | 34.69 ms |

About 800 ms for the first call against 35 ms for a warm one. For caretakers sending a report it does not matter. It would matter for a login or payment step where the user waits. ([screenshot](s3-5-cold-start-report-lines.png))

### Breaking it on purpose

I set `TABLE_NAME` to a table that does not exist and called the API.

- **Client:** `{"message":"Internal Server Error"}`, HTTP `500`.
- **Log:** `ResourceNotFoundException ... when calling the Scan operation`, pointing at the `table.scan` line. `POST` failed the same way, with `PutItem`.
- **Why the client sees so little:** a detailed error could tell an attacker table names and how the code is built. The detail belongs in the log.
- **Metric:** Lambda `Errors` went up and the success rate fell to 0%. I would alarm on `Errors >= 1` over one minute and send an email through SNS. (I did not build the alarm.)

Screenshots: [CloudWatch log](s3-6-cloudwatch-resource-not-found.png), [client output](s3-7-client-sees-500.png), [Monitor graphs](s3-8-monitor-errors-graph.png), [failed invocations](s3-9-failed-invocations-insights.png). I restored the variable afterwards and `GET` returned `200` again.

### Throttling

Stage throttling set to burst 2, rate 1 per second. 20 quick calls gave **4 × `200` and 16 × `429`**. This protects against too many calls (cost, database load, a looping script). It does not identify the caller. ([screenshot](s3-10-throttling-200-and-429.png))

## EC2 or serverless?

The company already has an EC2 server, and adding the API there costs almost nothing extra. I still chose serverless because the operations work decides it: no operating system to patch, no restarts that take the API down, and AWS carries more of the shared responsibility. Rough numbers: 300 calls a day is about 9,000 a month, while an EC2 instance runs 720 hours a month whether anyone calls or not.

## Known gaps

- The API is open (authorization `NONE`).
- `LabRole` is broader than needed.
- `GET` uses `Scan` with a limit of 50; a real list endpoint needs an index and paging.
- No alarm or notification is built.
