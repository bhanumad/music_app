import boto3

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

tables_to_delete = ['music']

for table_name in tables_to_delete:
    try:
        table = dynamodb.Table(table_name)
        table.delete()
        print(f"✅ Deleted: {table_name}")
    except Exception as e:
        print(f"❌ Error deleting {table_name}: {e}")