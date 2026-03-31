import json
import boto3
import uuid
from datetime import datetime

dynamodb = boto3.resource(
    'dynamodb',
    endpoint_url='http://host.docker.internal:4566',
    region_name='us-east-1',
    aws_access_key_id='test',
    aws_secret_access_key='test'
)

TABLE_NAME = 'books'

def lambda_handler(event, context):
    method = event.get('httpMethod', '')
    path = event.get('path', '')
    
    if method == 'POST' and path == '/books':
        return create_book(event)
    elif method == 'GET' and path == '/books':
        return get_all_books()
    elif method == 'GET' and path.startswith('/books/'):
        book_id = path.split('/')[-1]
        return get_book(book_id)
    else:
        return response(404, {'error': 'Route not found'})


def create_book(event):
    try:
        body = json.loads(event.get('body', '{}'))
        
        if not body.get('title') or not body.get('author'):
            return response(400, {'error': 'title and author are required'})
        
        book = {
            'id': str(uuid.uuid4()),
            'title': body['title'],
            'author': body['author'],
            'year': body.get('year', 'unknown'),
            'created_at': datetime.utcnow().isoformat()
        }
        
        table = dynamodb.Table(TABLE_NAME)
        table.put_item(Item=book)
        
        return response(201, {'message': 'Book created', 'book': book})
    
    except Exception as e:
        return response(500, {'error': str(e)})


def get_all_books():
    try:
        table = dynamodb.Table(TABLE_NAME)
        result = table.scan()
        books = result.get('Items', [])
        return response(200, {'books': books, 'count': len(books)})
    
    except Exception as e:
        return response(500, {'error': str(e)})


def get_book(book_id):
    try:
        table = dynamodb.Table(TABLE_NAME)
        result = table.get_item(Key={'id': book_id})
        book = result.get('Item')
        
        if not book:
            return response(404, {'error': 'Book not found'})
        
        return response(200, {'book': book})
    
    except Exception as e:
        return response(500, {'error': str(e)})


def response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps(body)
    }