import boto3
from botocore.exceptions import ClientError

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

def create_login_table():
    try:
        table = dynamodb.create_table(
            TableName='login',
            KeySchema=[
                {'AttributeName': 'email', 'KeyType': 'HASH'}  # Partition Key
            ],
            AttributeDefinitions=[
                {'AttributeName': 'email', 'AttributeType': 'S'}
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        table.wait_until_exists()
        print(" Login table created")
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("Login table already exists")
        else:
            raise e

create_login_table()