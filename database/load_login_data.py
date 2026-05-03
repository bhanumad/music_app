import boto3

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('login')

# 10 users based on student ID s4120371 and name BhanuchanduBochu
users = [
    {'email': 's41203710@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu0', 'password': '012345'},
    {'email': 's41203711@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu1', 'password': '123456'},
    {'email': 's41203712@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu2', 'password': '234567'},
    {'email': 's41203713@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu3', 'password': '345678'},
    {'email': 's41203714@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu4', 'password': '456789'},
    {'email': 's41203715@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu5', 'password': '567890'},
    {'email': 's41203716@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu6', 'password': '678901'},
    {'email': 's41203717@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu7', 'password': '789012'},
    {'email': 's41203718@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu8', 'password': '890123'},
    {'email': 's41203719@student.rmit.edu.au', 'user_name': 'BhanuchanduBochu9', 'password': '901234'},
]

def load_users():
    for user in users:
        table.put_item(Item=user)
        print(f"Added: {user['email']}")
    print("\n All 10 users loaded")

load_users()