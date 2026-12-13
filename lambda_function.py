# Lambda function for the fault-report API (step 3).
# Supplied by the course and used unchanged. My work in this step is the
# build around it, the tests, the measurements and the security reasoning.
#
# Environment variable: TABLE_NAME = felanmalningar
# POST /arenden -> validates JSON and the "beskrivning" field, saves the report (201)
# GET  /arenden -> returns up to 50 reports (200)

import json, os, uuid, datetime

import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def svar(status, data):
    return {"statusCode": status,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(data, ensure_ascii=False)}


def lambda_handler(event, context):
    metod = event["requestContext"]["http"]["method"]

    if metod == "POST":
        try:
            body = json.loads(event.get("body") or "{}")
        except json.JSONDecodeError:
            return svar(400, {"fel": "Ogiltig JSON"})

        if not body.get("beskrivning"):
            return svar(400, {"fel": "Fältet beskrivning saknas"})

        arende = {
            "id": str(uuid.uuid4()),
            "skapad": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "plats": body.get("plats", "okänd"),
            "beskrivning": body["beskrivning"],
        }
        table.put_item(Item=arende)
        return svar(201, arende)

    if metod == "GET":
        arenden = table.scan(Limit=50).get("Items", [])
        return svar(200, arenden)

    return svar(405, {"fel": "Metoden stöds inte"})
