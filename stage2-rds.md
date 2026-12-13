# Step 2: Managed database (EC2 + RDS MySQL)

The company's database shared a server with its application, so every restart or update took everything down. The requirement: the database must be reachable from the application server and from nowhere else.

```mermaid
flowchart LR
  U["User"] -->|"HTTP 80, SSH 22 (my IP)"| APP["EC2 app server (app-sg)"]
  APP -->|"TCP 3306, source app-sg"| DB[("RDS MySQL (db-sg)")]
  NET["Internet / my PC"] -. "TCP 3306 times out" .-> DB
```

Original as-built diagram (Swedish labels): [s2-as-built-original-sv.png](s2-as-built-original-sv.png)

## What I built

| Setting | Value |
| --- | --- |
| Engine | MySQL 8.4.11 on RDS, Single-AZ, `db.t3.micro`, 20 GiB `gp2` |
| Network | Default VPC, **Public access: No** |
| Access rule | `db-sg` has **one** inbound rule: MySQL/Aurora, TCP 3306, source = the app server's security group (`app-sg`), not an IP address |
| Why a security group and not an IP | An IP points at one machine and can change. A security group means every resource that carries it |

## Proving the controls work

Two settings each stop an outside connection on their own: no public IP, and a security group that only lets `app-sg` in. I tested both rather than assuming.

**From my own PC (outside AWS)**

```
PS> Resolve-DnsName <rds-endpoint>
    IPAddress 172.31.x.x                       # private address, not reachable from the internet
PS> Test-NetConnection <rds-endpoint> -Port 3306
    TcpTestSucceeded : False                   # times out
```

**From the EC2 app server**

```
$ timeout 5 bash -c 'echo > /dev/tcp/<rds-endpoint>/3306' && echo OPEN || echo CLOSED
OPEN
$ mysql -h <rds-endpoint> -u admin -pWRONGPASSWORD
ERROR 1045 (28000): Access denied ...          # the network path works, only the login fails
```

**Extra tests**

- **Rule removed:** I deleted the `db-sg` inbound rule and repeated the port check from EC2: `CLOSED`. After putting it back: `OPEN`. So that rule is what lets traffic in. ([screenshot](s2-10-rule-removed-then-restored.png))
- **Second server:** I started another server in `app-sg` and connected to the database without changing anything in `db-sg`. With an IP rule I would have had to add its address by hand. ([screenshot](s2-11-second-server-same-sg.png))
- **Least privilege:** I created `app_user` with rights on one database only. It sees 3 databases, `admin` sees 4 (it also sees `mysql` and `sys`).
- **TLS:** `\s` in the client showed `SSL: Not in use`, so the connection is not encrypted. See "Before production".

## Is the database in a private subnet?

No. The route table of its subnet has `0.0.0.0/0 → Internet Gateway`, so the subnet is **public**, as is normal in the default VPC. The database is protected by two controls (no public IP, and `db-sg`), not by the network layout. A private subnet would add a third control. ([route table screenshot](s2-5-route-table-public-subnet.png))

## Tags and leftovers

I tagged everything `Owner`, `Project=lab2`, `Environment=lab` and made a tag-based Resource Group to find what belongs to the solution.

| Check | Resources found |
| --- | --- |
| First look | 2 (the EC2 instance and `app-sg`) |
| After RDS was created | 4 (still missing `db-sg`, the disk volume and the network interface) |
| After tagging the missing ones | 7 |

The wizards had created `db-sg`, the EBS volume and the network interface without my tags. Tags are not inherited by resources created on the side. Next time I add the tags inside the wizard.

## Region and price

RDS MySQL `db.t3.micro`, Single-AZ, 20 GB gp2, on-demand, looked up in the AWS Pricing Calculator on 30 November 2026:

| Region | Per month |
| --- | --- |
| us-east-1 (N. Virginia) | 14.71 USD |
| eu-north-1 (Stockholm) | 14.81 USD |

Under 1% difference. For a Swedish customer I would use Stockholm. Multi-AZ would roughly double the instance cost.

## Before production

| Problem | Fix | Cost |
| --- | --- | --- |
| Connection not encrypted | Require TLS (`require_secure_transport=1` in a parameter group), clients use the RDS CA bundle | No fee; every client needs setting up, and old clients without TLS stop working |
| Single AZ, public subnet | Multi-AZ and a DB subnet group with private subnets | About double instance cost; admin access then goes through the app server or a bastion |
| Shared `admin` password | One account per person or service with minimal rights, password in Secrets Manager or IAM authentication | Secrets Manager costs per secret per month; the app must fetch the password |

Why shared logins are a problem: when someone leaves the password has to change everywhere, a leaked password affects everyone, and the logs show only the shared user name, not who did what.

## Evidence

The screenshots are the files starting with `s2-` in this repository. Account details, the database endpoint and my home network address are blacked out.

| File | Shows |
| --- | --- |
| 1-rds-available-connectivity | Status Available, VPC, subnet, AZ |
| 2-db-sg-single-inbound-rule | One rule: 3306 from `app-sg` |
| 3-show-databases-from-ec2 | Successful connection from EC2 |
| 4-connection-test-from-pc-fails | DNS and TCP test from my PC |
| 5-route-table-public-subnet | Route to the Internet Gateway |
| 6, 7, 8 | Resource Group at 2, 4 and 7 resources |
| 9-tls-not-in-use | `SSL: Not in use` |
| 10-rule-removed-then-restored | `CLOSED`, then `OPEN` |
| 11-second-server-same-sg | Second server connects without a rule change |
