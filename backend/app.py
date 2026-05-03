from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import boto3
from boto3.dynamodb.conditions import Key, Attr
from botocore.exceptions import ClientError

app = Flask(__name__)
app.secret_key = 'music-app-secret-key-2026'

AWS_REGION = 'us-east-1'
BUCKET_NAME = 's4120371-music-images'

dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
login_table = dynamodb.Table('login')
music_table = dynamodb.Table('music')
sub_table = dynamodb.Table('subscriptions')
s3_client = boto3.client('s3', region_name=AWS_REGION)

def get_image_url(artist_name):
    """Generate presigned URL for artist image from S3"""
    try:
        filename = artist_name.replace(' ', '') + '.jpg'
        url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': BUCKET_NAME, 'Key': filename},
            ExpiresIn=3600
        )
        return url
    except Exception:
        return ''

# ─────────────────────────────────────────
# PAGE ROUTES
# ─────────────────────────────────────────
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/main')
def main_page():
    if 'email' not in session:
        return redirect(url_for('index'))
    return render_template('main.html')

# ─────────────────────────────────────────
# AUTH API ROUTES
# ─────────────────────────────────────────
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email', '')
    password = data.get('password', '')

    response = login_table.get_item(Key={'email': email})
    user = response.get('Item')

    if user and user['password'] == password:
        session['email'] = email
        session['username'] = user['user_name']
        return jsonify({'success': True, 'username': user['user_name']})
    else:
        return jsonify({'success': False, 'message': 'email or password is invalid'})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email', '')
    username = data.get('username', '')
    password = data.get('password', '')

    response = login_table.get_item(Key={'email': email})
    if response.get('Item'):
        return jsonify({'success': False, 'message': 'The email already exists'})

    login_table.put_item(Item={
        'email': email,
        'user_name': username,
        'password': password
    })
    return jsonify({'success': True})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/session')
def get_session():
    if 'email' in session:
        return jsonify({'loggedIn': True, 'username': session['username'], 'email': session['email']})
    return jsonify({'loggedIn': False})

# ─────────────────────────────────────────
# MUSIC API ROUTES
# ─────────────────────────────────────────
@app.route('/api/query', methods=['POST'])
def query():
    if 'email' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401

    data = request.get_json()
    title = data.get('title', '').strip().lower()
    artist = data.get('artist', '').strip().lower()
    year = data.get('year', '').strip().lower()
    album = data.get('album', '').strip().lower()

    if not any([title, artist, year, album]):
        return jsonify({'success': False, 'message': 'At least one field required'})

    # Scan entire music table
    response = music_table.scan()
    items = response.get('Items', [])

    # Handle DynamoDB pagination (if table is large)
    while 'LastEvaluatedKey' in response:
        response = music_table.scan(
            ExclusiveStartKey=response['LastEvaluatedKey']
        )
        items.extend(response.get('Items', []))

    results = []
    for item in items:
        # Convert all fields to lowercase for comparison
        item_title  = item.get('title', '').lower()
        item_artist = item.get('artist', '').lower()
        item_year   = item.get('year', '').lower()
        item_album  = item.get('album', '').lower()

        # Check if search terms are contained in item fields
        # All filled fields must match (AND logic)
        match = True

        if title and title not in item_title:
            match = False
        if artist and artist not in item_artist:
            match = False
        if year and year not in item_year:
            match = False
        if album and album not in item_album:
            match = False

        if match:
            results.append({
                'title':       item['title'],
                'artist':      item['artist'],
                'year':        item['year'],
                'album':       item['album'],
                'image_url':   get_image_url(item['artist']),
                'title_album': item['title_album']
            })

    return jsonify({'success': True, 'results': results})

@app.route('/api/subscriptions', methods=['GET'])
def get_subscriptions():
    if 'email' not in session:
        return jsonify({'success': False}), 401

    response = sub_table.query(
        KeyConditionExpression=Key('email').eq(session['email'])
    )
    items = response.get('Items', [])

    subs = []
    for item in items:
        subs.append({
            'title': item['title'],
            'artist': item['artist'],
            'year': item['year'],
            'album': item['album'],
            'image_url': get_image_url(item['artist']),
            'title_album': item['title_album']
        })

    return jsonify({'success': True, 'subscriptions': subs})

@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    if 'email' not in session:
        return jsonify({'success': False}), 401

    data = request.get_json()
    sub_table.put_item(Item={
        'email': session['email'],
        'title_album': data['title_album'],
        'title': data['title'],
        'artist': data['artist'],
        'year': data['year'],
        'album': data['album']
    })
    return jsonify({'success': True})

@app.route('/api/remove', methods=['DELETE'])
def remove():
    if 'email' not in session:
        return jsonify({'success': False}), 401

    data = request.get_json()
    sub_table.delete_item(Key={
        'email': session['email'],
        'title_album': data['title_album']
    })
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)