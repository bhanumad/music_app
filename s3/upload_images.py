import boto3
import json
import requests
import os
from botocore.exceptions import ClientError

# AWS clients
s3 = boto3.client('s3', region_name='us-east-1')
BUCKET_NAME = 's4120371-music-images'

def create_bucket():
    try:
        s3.create_bucket(Bucket=BUCKET_NAME)
        print(f"✅ Bucket '{BUCKET_NAME}' created!")
    except ClientError as e:
        if e.response['Error']['Code'] == 'BucketAlreadyOwnedByYou':
            print(f"⚠️ Bucket already exists - skipping creation")
        else:
            raise e

def download_and_upload_images():
    # Load JSON file
    with open('2026a2_songs.json', 'r') as f:
        data = json.load(f)

    songs = data['songs']

    # Track which URLs we already uploaded (avoid duplicates)
    uploaded_urls = set()
    success_count = 0
    skip_count = 0

    for song in songs:
        img_url = song['img_url']

        # Skip if we already uploaded this image
        if img_url in uploaded_urls:
            skip_count += 1
            continue

        try:
            # Extract filename from URL
            # e.g. "TaylorSwift.jpg" from the full URL
            filename = img_url.split('/')[-1]

            # Download image from URL
            response = requests.get(img_url, timeout=10)
            response.raise_for_status()

            # Upload to S3
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=filename,
                Body=response.content,
                ContentType='image/jpeg'
            )

            uploaded_urls.add(img_url)
            success_count += 1
            print(f"Uploaded: {filename}")

        except Exception as e:
            print(f"Error with {img_url}: {e}")

    print(f"\nDone! {success_count} images uploaded, {skip_count} duplicates skipped")

# Run both functions
create_bucket()
download_and_upload_images()