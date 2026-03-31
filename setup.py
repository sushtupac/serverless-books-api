import boto3

def setup_localstack():
    dynamodb = boto3.resource(
        'dynamodb',
        endpoint_url='http://localhost:4566',
        region_name='us-east-1',
        aws_access_key_id='test',
        aws_secret_access_key='test'
    )

    print("Creating DynamoDB table...")
    
    try:
        table = dynamodb.create_table(
            TableName='books',
            KeySchema=[
                {'AttributeName': 'id', 'KeyType': 'HASH'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'id', 'AttributeType': 'S'}
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        table.wait_until_exists()
        print("Table created successfully.")
    
    except Exception as e:
        if 'ResourceInUseException' in str(e):
            print("Table already exists.")
        else:
            raise e

    print("Creating Lambda function...")
    
    import zipfile, os
    
    with zipfile.ZipFile('lambda.zip', 'w') as z:
        z.write('lambda_function.py')
    
    lambda_client = boto3.client(
        'lambda',
        endpoint_url='http://localhost:4566',
        region_name='us-east-1',
        aws_access_key_id='test',
        aws_secret_access_key='test'
    )
    
    with open('lambda.zip', 'rb') as f:
        zip_bytes = f.read()
    
    try:
        lambda_client.create_function(
            FunctionName='books-api',
            Runtime='python3.11',
            Role='arn:aws:iam::000000000000:role/lambda-role',
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': zip_bytes},
            Timeout=30
        )
        print("Lambda function created.")
    
    except Exception as e:
        if 'ResourceConflictException' in str(e):
            print("Lambda already exists.")
        else:
            raise e

    print("Creating API Gateway...")
    
    apigw = boto3.client(
        'apigateway',
        endpoint_url='http://localhost:4566',
        region_name='us-east-1',
        aws_access_key_id='test',
        aws_secret_access_key='test'
    )
    
    api = apigw.create_rest_api(name='books-api')
    api_id = api['id']
    
    resources = apigw.get_resources(restApiId=api_id)
    root_id = resources['items'][0]['id']
    
    books_resource = apigw.create_resource(
        restApiId=api_id,
        parentId=root_id,
        pathPart='books'
    )
    books_id = books_resource['id']
    
    for method in ['GET', 'POST']:
        apigw.put_method(
            restApiId=api_id,
            resourceId=books_id,
            httpMethod=method,
            authorizationType='NONE'
        )
        apigw.put_integration(
            restApiId=api_id,
            resourceId=books_id,
            httpMethod=method,
            type='AWS_PROXY',
            integrationHttpMethod='POST',
            uri=f'arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:000000000000:function:books-api/invocations'
        )
    
    apigw.create_deployment(restApiId=api_id, stageName='dev')
    
    print(f"\nSetup complete.")
    print(f"API ID: {api_id}")
    print(f"\nYour API endpoints:")
    print(f"  POST http://localhost:4566/restapis/{api_id}/dev/_user_request_/books")
    print(f"  GET  http://localhost:4566/restapis/{api_id}/dev/_user_request_/books")

if __name__ == '__main__':
    setup_localstack()