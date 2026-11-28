import json
import logging
import os
import time

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE_NAME = os.getenv("TABLE_NAME", "visitorCount")

# Built once per execution environment (during init) and reused by warm invocations
_table = boto3.resource(
    "dynamodb", region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-2")
).Table(TABLE_NAME)

_cold_start = True


def lambda_handler(event, context):
    global _cold_start
    cold, _cold_start = _cold_start, False
    started = time.perf_counter()
    try:
        response = _table.update_item(
            Key={'id': 'count'},
            UpdateExpression='ADD #c :inc',
            ExpressionAttributeNames={'#c': 'count'},
            ExpressionAttributeValues={':inc': 1},
            ReturnValues='UPDATED_NEW'
        )
        count = int(response["Attributes"]["count"])
    except Exception:
        # Log the failure, then re-raise so Lambda still reports an Error
        logger.exception(
            "update_item failed",
            extra={"outcome": "error", "table": TABLE_NAME, "cold_start": cold},
        )
        raise

    logger.info(
        "visit counted",
        extra={
            "outcome": "ok",
            "count": count,
            "duration_ms": round((time.perf_counter() - started) * 1000, 1),
            "route": (event or {}).get("routeKey"),
            "cold_start": cold,
        },
    )
    return {
        "statusCode": 200,
        "body": json.dumps({"count": count})
    }
