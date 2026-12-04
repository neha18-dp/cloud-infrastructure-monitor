
import boto3

REGION = "ap-south-1"
TABLE_NAME = "ServerMetrics"

try:
    dynamodb = boto3.resource(
        "dynamodb",
        region_name=REGION
    )

    table = dynamodb.Table(TABLE_NAME)

    response = table.scan(Limit=1)

    print("DynamoDB connection successful!")
    print("Table:", TABLE_NAME)
    print("Records retrieved:", len(response["Items"]))

    if response["Items"]:
        print("Available fields:")
        print(list(response["Items"][0].keys()))

except Exception as e:
    print("DynamoDB connection failed!")
    print("Error:", e)
