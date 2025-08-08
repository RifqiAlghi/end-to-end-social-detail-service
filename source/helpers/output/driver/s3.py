from boto3 import client
import atexit

from helpers.output.driver import OutputDriver


S3_KEY='GLZG2JTWDFFSCQVE7TSQ'
S3_SECRET_KEY='VjTXOpbhGvYjDJDAt2PNgbxPKjYA4p4B7Btmm4Tw'
S3_ENDPOINT='http://10.12.1.149:8000'

class S3OutputDriver(OutputDriver):
    def __init__(self, *args, **kwargs):
        super(S3OutputDriver, self).__init__(*args, **kwargs)
        err = Exception('Invalid config s3')
        self.client = client(
            's3',
            aws_access_key_id=S3_KEY,
            aws_secret_access_key=S3_SECRET_KEY,
            endpoint_url=S3_ENDPOINT,
            region_name='us',
            use_ssl=False
        )
        atexit.register(self.close)

    def put(self, path: str, content: str | bytes, **kwargs):
        if not path.lower().startswith('s3://'): raise Exception('invalid path s3')
        if not isinstance(content, (str, bytes)): raise Exception('content s3 is only str or bytes')
        splitedPath = path[len('s3://'):].split('/')
        bucket = splitedPath.pop(0)
        self.client.put_object(Bucket=bucket, Key='/'.join(splitedPath), Body=content)

    def close(self):
        self.client.close()
