
import boto3
import pandas as pd

REGION = "ap-south-1"
TABLE_NAME = "ServerMetrics"


def fetch_metrics():

    dynamodb = boto3.resource(
        "dynamodb",
        region_name=REGION
    )

    table = dynamodb.Table(TABLE_NAME)

    response = table.scan()

    items = response.get("Items", [])

    # Retrieve remaining records if scan is paginated
    while "LastEvaluatedKey" in response:
        response = table.scan(
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        items.extend(response.get("Items", []))

    if not items:
        return pd.DataFrame()

    df = pd.DataFrame(items)

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    for column in ["cpu_usage", "memory_usage", "disk_usage"]:
        df[column] = pd.to_numeric(df[column])

    df = df.sort_values("timestamp")

    return df
