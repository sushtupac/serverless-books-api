# Serverless Books API

A REST API built on AWS serverless architecture. No servers to manage.

## Architecture
```
Client → API Gateway → Lambda (Python) → DynamoDB
```

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /books | Add a new book |
| GET | /books | Get all books |
| GET | /books/{id} | Get one book by ID |

## Example

Add a book:
```bash
curl -X POST /books \
  -H "Content-Type: application/json" \
  -d '{"title": "The Phoenix Project", "author": "Gene Kim", "year": "2013"}'
```

Response:
```json
{
  "message": "Book created",
  "book": {
    "id": "b45507f5-80af-403b-a831-3a0477c336c6",
    "title": "The Phoenix Project",
    "author": "Gene Kim",
    "year": "2013",
    "created_at": "2026-03-31T08:41:32.057021"
  }
}
```

## AWS Services Used

| Service | Purpose |
|---------|---------|
| API Gateway | HTTP routing, request validation |
| Lambda | Python business logic, serverless compute |
| DynamoDB | NoSQL data persistence, single-digit ms latency |
| IAM | Least-privilege execution role for Lambda |

## Local Development

Uses LocalStack to simulate AWS services locally:
```bash
# Start LocalStack
$env:LOCALSTACK_ACKNOWLEDGE_ACCOUNT_REQUIREMENT=1; localstack start

# Deploy infrastructure
python setup.py

# Test
Invoke-WebRequest -Uri "http://localhost:4566/restapis/{api-id}/dev/_user_request_/books" -Method GET -UseBasicParsing
```

## Project Structure
```
├── lambda_function.py   # Lambda handler — routing + business logic
├── setup.py             # Infrastructure setup script
└── README.md
```

## What I Learned

- How API Gateway routes HTTP requests to Lambda functions
- How Lambda functions are triggered by events, not running continuously
- How DynamoDB stores and retrieves schemaless JSON documents
- How IAM execution roles give Lambda permission to access DynamoDB
- Why serverless is cheaper than EC2 — you pay only per invocation