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
import aiohttp
import asyncio

class Groperti(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = 'https://groperti.com/jual/rumah'
        self.url = 'https://api-gromain-jpn.groperti.com/house-list'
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
        
    
    async def fetch_page(self, session, page, limit=100):
        headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
        'Connection': 'keep-alive',
        # 'If-None-Match': 'W/"6811-Kryze6M9X9AMXIsBEeFcewFQdi0"',
        'Origin': 'https://groperti.com',
        'Referer': 'https://groperti.com/',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-site',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
        'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Linux"',
    }

        params = {
            'type': 'rumah',
            'sell_type': 'jual',
            'page': str(page),
            'perPage': str(limit),
            'status': 'ACTIVE',
        }
        async with session.get(self.url, params=params, headers=headers) as response:
            return await response.json()
    
    async def get_list_house(self):
        try:
            async with aiohttp.ClientSession() as session:
                self.log.info("Mengambil data rumah")
                first_page_json = await self.fetch_page(session, page=1)
                
                total_pages = first_page_json.get("data", {}).get("totalPage", 1)
                
                all_data = first_page_json.get("data", {}).get("data", [])
                
                tasks = [
                    self.fetch_page(session, page=p)
                    for p in range(2, total_pages + 1)
                ]
                
                results = await asyncio.gather(*tasks)
                
                for res in results:
                    all_data.extend(res.get("data", {}).get("data", []))
                
                return all_data
        except Exception as e:
            print(f"Error saat mengambil data rumah: {e}")
            return []
                
    
    async def main(self):
        data = await self.get_list_house()
        
        for item in data:
            id = item.get("_id")
            
            domain = urlparse(self.base_url).netloc
            
            s3_path = f"s3://datalake/data/descriptive/groperti/{id}.json"
            
            data_path = f"downloads/{id}.json"
            with open(data_path, "w", encoding="utf-8") as f:
                json.dump(item, f, indent=2, ensure_ascii=False)
            self.log.success(f"success get data {id}")

            
            file_size = os.path.getsize(data_path)
        
            metadata = self.metadata.generate(
                link= self.url,
                tags=[domain, 'deskriptif', 'swasta'],
                source=domain,
                title="Jual Beli Properti Rumah",
                category="Properti",
                sub_category="Dijual",
                path_data = s3_path,
                path = [s3_path],
                region = 'indonesia',
                level = 'national',
                schedule_interval = 'one_time',
                crawl_method = 'API',
                content_type = ['json'],
                file_size = file_size
            )
        
            with open(f'metadata/{id}.json', 'w') as f:
                json.dump(metadata, f, indent=2)
            self.log.success(f"success get metadata {id}")
            
            
            
        
        print(len(data))
        
            
    