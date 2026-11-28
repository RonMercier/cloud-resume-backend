import json
import logging
import os
import time

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE_NAME = os.getenv("TABLE_NAME", "visitorCount")


def _get_table():
    # Construct the resource each time (or memoize after first call)
    dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-2"))
    return dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    started = time.perf_counter()
    try:
        table = _get_table()
        response = table.update_item(
            Key={'id': 'count'},
            UpdateExpression='ADD #c :inc',
            ExpressionAttributeNames={'#c': 'count'},
            ExpressionAttributeValues={':inc': 1},
            ReturnValues='UPDATED_NEW'
        )
        count = int(response["Attributes"]["count"])
    except Exception:
        # Log the failure, then re-raise so Lambda still reports an Error
        logger.exception("update_item failed", extra={"outcome": "error", "table": TABLE_NAME})
        raise

    logger.info(
        "visit counted",
        extra={
            "outcome": "ok",
            "count": count,
            "duration_ms": round((time.perf_counter() - started) * 1000, 1),
            "route": (event or {}).get("routeKey"),
        },
    )
    return {
        "statusCode": 200,
        "body": json.dumps({"count": count})
    }
