# Step 1: One server (EC2 + S3)

A small company needs a simple website. I started with one EC2 web server and S3 for static files.

```mermaid
flowchart LR
  V["Visitor"] -->|"HTTP 80, open to all"| EC2["EC2 t3.micro, Apache"]
  A["Me (admin)"] -->|"SSH 22, my IP only"| EC2
  V -->|"HTTP"| S3W[("S3 website bucket, public read")]
  P["Presigned link (expires)"] --> S3P[("S3 private bucket")]
```

## What I built

- EC2 `t3.micro`, Amazon Linux 2023, Apache web server. Small instance because the site is simple and the budget is small.
- Security group: HTTP 80 open to everyone (it is a public site), SSH 22 changed from `0.0.0.0/0` to my own IP (`/32`).
- Two S3 buckets:
  - **Website bucket:** Block Public Access off and a read-only bucket policy (`s3:GetObject`), because the content is meant to be public. The policy gives no upload, change or delete rights.
  - **Private bucket:** Block Public Access on. Without a link it returns `AccessDenied`; a presigned URL gives temporary access.

## SSH log check (before I limited port 22)

I searched the SSH log with `journalctl` on the server.

- `invalid user`: 0 matches, so nobody had tried guessed usernames.
- A wider search showed one outside IP opening a connection to port 22 and closing it before login (`[preauth]`). It looks like an automatic scanner checking whether SSH is open.
- The server had only been running for a few hours, so this is a single contact, not an attack. It still shows that a public IP is found quickly.

Result: SSH limited to my own IP.

## Region and price

I measured the connection time from my PC, five times to each region, and took the middle value.

| Region | Connect time | EC2 price (Linux, on-demand) |
| --- | --- | --- |
| us-east-1 (N. Virginia) | 0.136 s | about 0.0104 USD/hour |
| eu-north-1 (Stockholm) | 0.033 s | about 0.0108 USD/hour (4% higher) |

A web page makes many requests (30 to 50), so the difference adds up. For a Swedish customer I would use Stockholm: faster, and the data stays in the EU. The price difference is small.

## EC2 or serverless for this site?

EC2 runs and bills all the time, and I patch it myself. Lambda runs only when a request arrives and AWS manages the servers. For a small site with few visitors I would use S3 for the static pages and Lambda for anything dynamic. That is what step 3 does.

## Evidence

| File | Shows |
| --- | --- |
| [1-ec2-running.png](s1-1-ec2-running.png) | Instance running |
| [2-security-group-ssh-my-ip.png](s1-2-security-group-ssh-my-ip.png) | Port 80 open, port 22 limited to my IP (source blacked out) |
| [3-ssh-log-check.png](s1-3-ssh-log-check.png) | The SSH log search |
| [4-s3-static-website-bucket.png](s1-4-s3-static-website-bucket.png) | Website bucket with the uploaded page |

Screenshots have account details and my IP address blacked out.
