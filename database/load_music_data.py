import boto3
import json
from botocore.exceptions import ClientError

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('music')

def load_music_data():
    # Load the JSON file
    with open('2026a2_songs.json', 'r') as f:
        data = json.load(f)
    
    songs = data['songs']
    success_count = 0
    error_count = 0

    for song in songs:
        try:
            # Combine title + album to make sort key unique
            # This prevents duplicates like Taylor Swift "Delicate"
            title_album = f"{song['title']}#{song['album']}"

            table.put_item(Item={
                'artist':      song['artist'],
                'title_album': title_album,    # Sort Key
                'title':       song['title'],  # Keep original title too
                'album':       song['album'],
                'year':        song['year'],
                'image_url':   song['img_url']
            })
            success_count += 1
            print(f"Loaded: {song['artist']} - {song['title']}")

        except ClientError as e:
            error_count += 1
            print(f"Error loading {song['title']}: {e}")

    print(f"\nDone! {success_count} songs loaded, {error_count} errors")

load_music_data()