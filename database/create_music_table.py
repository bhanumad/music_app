import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

def create_music_table():
    try:
        table = dynamodb.create_table(
            TableName='music',
            KeySchema=[
                {'AttributeName': 'artist',     'KeyType': 'HASH'},   # Partition Key
                {'AttributeName': 'title_album', 'KeyType': 'RANGE'}, # Sort Key (title#album)
            ],
            AttributeDefinitions=[
                {'AttributeName': 'artist',     'AttributeType': 'S'},
                {'AttributeName': 'title_album', 'AttributeType': 'S'},
                {'AttributeName': 'year',        'AttributeType': 'S'},
                {'AttributeName': 'album',       'AttributeType': 'S'},
            ],
            # LSI - artist + year
            # Use: "Find all Jimmy Buffett songs from 1974"
            LocalSecondaryIndexes=[
                {
                    'IndexName': 'artist-year-index',
                    'KeySchema': [
                        {'AttributeName': 'artist', 'KeyType': 'HASH'},
                        {'AttributeName': 'year',   'KeyType': 'RANGE'},
                    ],
                    'Projection': {'ProjectionType': 'ALL'}
                }
            ],
            # GSI - year + album
            # Use: "Find ALL songs from 1996 across all artists"
            GlobalSecondaryIndexes=[
                {
                    'IndexName': 'year-album-index',
                    'KeySchema': [
                        {'AttributeName': 'year',  'KeyType': 'HASH'},
                        {'AttributeName': 'album', 'KeyType': 'RANGE'},
                    ],
                    'Projection': {'ProjectionType': 'ALL'}
                }
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        table.wait_until_exists()
        print("Music table created")
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("Music table already exists")
        else:
            raise e

create_music_table()