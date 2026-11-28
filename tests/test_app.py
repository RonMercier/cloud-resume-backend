import json
import os

# Region and dummy credentials must exist before `app` is imported, because app
# builds its DynamoDB resource at import time (once per Lambda environment).
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-2")
os.environ.setdefault("AWS_ACCESS_KEY_ID", "testing")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "testing")

import boto3
from moto import mock_aws

from app import lambda_handler


@mock_aws
def test_lambda_handler_increments_count():
    # Arrange: create a mocked DynamoDB table and seed an item
    dynamodb = boto3.resource("dynamodb", region_name="us-east-2")
    table = dynamodb.create_table(
        TableName="visitorCount",
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    table.put_item(Item={"id": "count", "count": 0})

    # Act
    resp = lambda_handler({}, {})
    body = json.loads(resp["body"])

    # Assert
    assert resp["statusCode"] == 200
    assert body["count"] == 1
