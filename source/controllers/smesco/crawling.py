from controllers import Controllers
from bs4 import BeautifulSoup
import requests
from redis import Redis
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import re
import json
from helpers.metadata import Metadata
from s3 import S3
from rabbitmq.rabbitmq import RabbitMQ
from controllers.notification.message_bot import MessageBot
from urllib.parse import urlparse
import os
from datetime import datetime
import hashlib

class Smesco(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.url = "https://smesco.go.id/ukm/peta-sebaran"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
        }
        self.requests = requests.Session()
        self.redis = Redis(host=self.config.get('ssdb', 'host'), port=6379, db=8)
        retries = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"],
            raise_on_status=False
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.requests.mount('https://', adapter)
        self.requests.mount('http://', adapter)
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.bot = MessageBot()
        
    
    def get_umkm(self, kabupaten: str):
        cookies = {
        '_ga': 'GA1.1.1316927156.1753862883',
        'XSRF-TOKEN': 'eyJpdiI6ImtwNVYrT1hqZFU1cm11ZUFvL1oyRmc9PSIsInZhbHVlIjoiWXdQZWpVbTREamtjdzdNcTlEalBYMk43c0YzS3h6dVQ3cTg3NGlobi9oakZLK1FHY0JqNXNRSDNFUUtMT3dlK1RUcG9ETHhzbWtWQXczaGFLamdwb1BISUpDSlhvOUFmR2hkVW1xdHNPc2ZFTnhBRkM1UzRtVEN4eDZPbTNialoiLCJtYWMiOiJlNGE0NTNhMWEyYmY1YTg0M2Y3MzVkYjMzOTUzMjg0YWMwNjkwZmNjYzE3NjY2NDU0MDBlNDVkOWQ3ZjBkNWU5In0%3D',
        'smesco_indonesia_session': 'eyJpdiI6ImJEK2xJTldmV1VNdzZlOXVrUGFSeFE9PSIsInZhbHVlIjoiUUpTVStRNXpjZzdCYnorMy81WitjNG9oOHdHSWEwd3g0Y0x5S08vOGQ5dk84ZytCbFZ4SEZYOVZvVG1NSlBRSml0ckJwdFFBbVRmV0VGM0RLNmNpbUNKMmVWOGl4R1pKWElIM2Fsai9jU2hiUjNrcURQWFN2TGtna0FPM3UrWWYiLCJtYWMiOiI2ZGFhNjVjZmFiNWNhZTc0N2RjNjZmMDFjZmFiZGM2ZDMzNWJmNGUyMjNjN2RiM2E2Y2Q2YWY2ZGYyZTM2ZjZiIn0%3D',
        '_ga_98DY3VYE25': 'GS2.1.s1753862882$o1$g1$t1753863985$j58$l0$h0',
        }

        headers = {
            'accept': 'application/json, text/javascript, */*; q=0.01',
            'accept-language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
            'priority': 'u=1, i',
            'referer': 'https://smesco.go.id/ukm/peta-sebaran',
            'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Linux"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'x-requested-with': 'XMLHttpRequest',
            # 'cookie': '_ga=GA1.1.1316927156.1753862883; XSRF-TOKEN=eyJpdiI6ImtwNVYrT1hqZFU1cm11ZUFvL1oyRmc9PSIsInZhbHVlIjoiWXdQZWpVbTREamtjdzdNcTlEalBYMk43c0YzS3h6dVQ3cTg3NGlobi9oakZLK1FHY0JqNXNRSDNFUUtMT3dlK1RUcG9ETHhzbWtWQXczaGFLamdwb1BISUpDSlhvOUFmR2hkVW1xdHNPc2ZFTnhBRkM1UzRtVEN4eDZPbTNialoiLCJtYWMiOiJlNGE0NTNhMWEyYmY1YTg0M2Y3MzVkYjMzOTUzMjg0YWMwNjkwZmNjYzE3NjY2NDU0MDBlNDVkOWQ3ZjBkNWU5In0%3D; smesco_indonesia_session=eyJpdiI6ImJEK2xJTldmV1VNdzZlOXVrUGFSeFE9PSIsInZhbHVlIjoiUUpTVStRNXpjZzdCYnorMy81WitjNG9oOHdHSWEwd3g0Y0x5S08vOGQ5dk84ZytCbFZ4SEZYOVZvVG1NSlBRSml0ckJwdFFBbVRmV0VGM0RLNmNpbUNKMmVWOGl4R1pKWElIM2Fsai9jU2hiUjNrcURQWFN2TGtna0FPM3UrWWYiLCJtYWMiOiI2ZGFhNjVjZmFiNWNhZTc0N2RjNjZmMDFjZmFiZGM2ZDMzNWJmNGUyMjNjN2RiM2E2Y2Q2YWY2ZGYyZTM2ZjZiIn0%3D; _ga_98DY3VYE25=GS2.1.s1753862882$o1$g1$t1753863985$j58$l0$h0',
        }
        
        prefix = 'KOTAMADYA' if 'Kota' in kabupaten.title() else 'KABUPATEN'
        params = {
            'name': f'{prefix} {kabupaten}',
        }
        
        try:
            response = self.requests.get('https://smesco.go.id/api/ukm/opt/city', params=params, cookies=cookies, headers=headers, verify=False)

            data = response.json()
            return data
        except Exception as e:
            self.log.error(f"Error occurred: {str(e)}")
            
    async def pusher(self):
        with open('controllers/smesco/data.json', 'r') as f:
            data = json.load(f)
        
        for kabupaten in data:
            nama_provinsi = kabupaten['nama_provinsi']
            nama_kabkota = kabupaten['nama_kabkota']
            self.output.put(json.dumps({
                'nama_provinsi': nama_provinsi,
                'nama_kabkota': nama_kabkota
            }), ttr=3600)
            self.log.success(f"pusher {nama_provinsi} {nama_kabkota}")
            
    async def handler(self, job):
        data = self.get_umkm(job['nama_kabkota'])
        data['date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data['province'] = job['nama_provinsi']
        data['city'] = job['nama_kabkota']
        
        domain = urlparse(self.url).netloc
        
        id = hashlib.md5(f'{data["city"]}-{data["province"]}'.encode("utf-8")).hexdigest()
        
        key_redis = f"smesco:{id}"
        if self.redis.exists(key_redis):
            self.log.info(f"📌 data already exist in redis: {id}")
            return
        
        self.redis.set(key_redis, '1')

        s3_path = f"s3://datalake/data/statistics/smesco/peta_sebaran_ukm/{job['nama_kabkota'].replace(' ', '_').lower()}.json"
        
        metadata = self.metadata.generate(
            link= self.url,
            tags=[domain, 'statistik', 'pemerintah'],
            source=domain,
            title="Peta Persebaran UKM di Indonesia",
            category="Ekonomi",
            path_data = s3_path,
            path = [s3_path],
            region = 'indonesia',
            level = 'national',
            schedule_interval = 'yearly',
            crawl_method = 'API',
            content_type = ['json']
        )
        
        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
        self.log.success(f"success upload to s3 {s3_path}")
        
        message = json.dumps(metadata)
        self.rabbit.send('portal.request', 'portal.request.se', message)
        self.log.success(f"success send metadata to rabbitmq {data['city']}")
        
        message_bot = f'Success send to S3 and send to rabbitmq {data["city"]}'
            
        self.bot.send_notif(metadata["source"], 4, message_bot, s3_path, "Ekonomi")
        
    
    # async def main(self):
    #     os.makedirs('metadata', exist_ok=True)
    #     with open('controllers/smesco/data.json', 'r') as f:
    #         data = json.load(f)
        
    #     for kabupaten in data:
    #         data = self.get_umkm(kabupaten['nama_kabkota'].upper())
    #         data['date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #         data['province'] = kabupaten['nama_provinsi']
    #         data['city'] = kabupaten['nama_kabkota']
            
    #         domain = urlparse(self.url).netloc
            
    #         id = hashlib.md5(f'{data["city"]}-{data["province"]}'.encode("utf-8")).hexdigest()
            
    #         key_redis = f"smesco:{id}"
    #         if self.redis.exists(key_redis):
    #             self.log.info(f"📌 data already exist in redis: {id}")
    #             continue
            
    #         self.redis.set(key_redis, '1')

    #         s3_path = f"s3://datalake/data/statistics/smesco/peta_sebaran_ukm/{kabupaten['nama_kabkota'].replace(' ', '_').lower()}.json"
            
    #         metadata = self.metadata.generate(
    #             link= self.url,
    #             tags=[domain, 'statistik', 'pemerintah'],
    #             source=domain,
    #             title="Peta Persebaran UKM di Indonesia",
    #             category="Ekonomi",
    #             path_data = s3_path,
    #             path = [s3_path],
    #             region = 'indonesia',
    #             level = 'national',
    #             schedule_interval = 'yearly',
    #             crawl_method = 'API',
    #             content_type = ['json']
    #         )
            
    #         S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
    #         self.log.success(f"success upload to s3 {s3_path}")
            
    #         message = json.dumps(metadata)
    #         self.rabbit.send('portal.request', 'portal.request.se', message)
    #         self.log.success(f"success send metadata to rabbitmq {data['city']}")
            
    #         message_bot = f'Success send to S3 and send to rabbitmq {data["city"]}'
                
    #         self.bot.send_notif(metadata["source"], 4, message_bot, s3_path, "Ekonomi")
            
            # with open(f'metadata/{kabupaten["nama_kabkota"].replace(" ", "_").lower()}.json', 'w') as f:
            #     json.dump(metadata, f, indent=2)
            # self.log.success(f"success get metadata {kabupaten['nama_kabkota']}")
        
            # with open(f'downloads/{kabupaten['nama_kabkota'].replace(" ", "_").lower()}.json', 'w') as f:
            #     json.dump(data, f, indent=2)
            # self.log.success(f"success get {kabupaten['nama_kabkota']}")
            
    
        