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

class CariProperti(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.redis = Redis(host=self.config.get('ssdb', 'host'), port=6379, db=8)
        self.base_url = 'https://cariproperti.com/'
        self.delay_detail = 1
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.bot = MessageBot()
        
    async def fetch_page(self, session, page):
        headers = {
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
            'baggage': 'sentry-environment=production,sentry-release=main-cariproperti%402.1.10%2B1038,sentry-public_key=2d4e66082d8840b18ac7b04c83a38c22,sentry-trace_id=4ce0fcbecf64467d9398331d211e101e,sentry-sample_rate=0.25,sentry-transaction=%2F%5Bslug%5D,sentry-sampled=false',
            'sentry-trace': '4ce0fcbecf64467d9398331d211e101e-a895bbcb804182ef-0',
            'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
        }
        
        params = {
            'first_search': '1',
            'dir': 'asc',
            'order': 'price_start',
            'category': '',
            'page': str(page),
            'latitude': '-6.1111',
            'longitude': '106.1111',
            'radius': '3',
            'lowest_price': '',
            'sortType': '',
            'lowestPrice': '',
            'bedroom': '',
            'bathroom': '',
            'min_price': '',
            'max_price': '',
            'min_property_area': '',
            'max_property_area': '',
            'min_land_area': '',
            'max_land_area': '',
            'immediate': 'false',
            'filter_type': 'kota_mandiri',
            'kota_mandiri_id': '4',
        }
        
        async with session.get('https://api.cariproperti.com/api/search-cluster', params=params, headers=headers) as response:
            return await response.json()
        
    
    async def get_list_house(self):
        all_data = []
        page = 1
        self.log.info("🔎 Mulai mengambil semua data rumah BSD City...")
        try:
            async with aiohttp.ClientSession() as session:
                while True:
                    page_data = await self.fetch_page(session, page=page)
                    
                    if not page_data or len(page_data.get("data", [])) == 0:
                        self.log.info(f"✅ Tidak ada data di halaman {page}, selesai.")
                        break
                    
                    self.log.success(f"✅ Berhasil mengambil {len(page_data)} data dari halaman {page}")
                    all_data.extend(page_data.get("data", []))
                    
                    page += 1
                    
        except Exception as e:
            self.log.error(f"Error saat mengambil data rumah: {e}")
            return []
        
        return all_data
    
    def clean_html(self, raw_html: str) -> str:
        if not raw_html:
            return ""
        
        soup = BeautifulSoup(raw_html, "html.parser")
        text = soup.get_text(separator=" ", strip=True)  # pakai spasi agar rapi
        text = re.sub(r"\s+", " ", text)  # hapus spasi berlebih
        return text
    
    async def get_detail(self, slug):
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}{slug}"
                self.log.info(f"🔎 Mengambil detail rumah: {url}")

                async with session.get(url) as response:
                    if response.status != 200:
                        self.log.error(f"⚠️ Gagal request {url}, status: {response.status}")
                        return {}

                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')

                    
                    script_tag = soup.find('script', id='__NEXT_DATA__')
                    if not script_tag or not script_tag.string:
                        self.log.error(f"⚠️ Tidak menemukan data __NEXT_DATA__ di {url}")
                        return {}

                    
                    try:
                        res_json = json.loads(script_tag.string)
                        data = res_json.get('props', {}).get('pageProps', {}).get('cluster_data', {})
                        
                        if 'main_article' in data:
                            self.clean_html(data['main_article'])
                        
                        if 'facilities_article' in data:
                            self.clean_html(data['facilities_article'])
                        
                        if 'location_article' in data:
                            self.clean_html(data['location_article'])
                        
                        if 'recommendations' in data:
                            del data['recommendations']
                        
                        await asyncio.sleep(self.delay_detail)

                        return {
                            'url': url,
                            'data': data
                        }

                    except json.JSONDecodeError:
                        self.log.error(f"❌ Gagal decode JSON dari {url}")
                        return {}
        except Exception as e:
            self.log.error(f"Error saat mengambil data detail rumah: {e}")
            return {}
                
    
    
    async def main(self):
        data = await self.get_list_house()
        
        for item in data:
            id = item.get("id")
            self.log.info(f"📌 get data {id}")
            
            detail_element = await self.get_detail(item.get("slug"))
            url = detail_element.get("url")
            detail = detail_element.get("data", {})
            
            with open(f"downloads/{id}.json", "w", encoding="utf-8") as f:
                json.dump(detail, f, indent=2, ensure_ascii=False)
            self.log.success(f"success get data {id}")
            
            file_size = os.path.getsize(f"downloads/{id}.json")
    
            domain = urlparse(self.base_url).netloc
        
            s3_path = f"s3://datalake/data/descriptive/cariproperticom/{id}.json"
        
            metadata = self.metadata.generate(
                link= url,
                tags=[domain, 'deskriptif', 'swasta'],
                source=domain,
                title="Jual Beli Properti Rumah",
                category="Properti",
                sub_category="Dijual",
                description= detail.get("main_article"),
                path_data = s3_path,
                path = [s3_path],
                region = 'indonesia',
                level = 'national',
                schedule_interval = 'one_time',
                crawl_method = 'API',
                content_type = ['json'],
                file_size = file_size
            )
            
            with open(f"metadata/{id}.json", "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            self.log.success(f"success get metadata {id}")
            
            # S3.upload_json(s3_path.replace("s3://datalake/", ""), detail)
            # self.log.success(f"success upload to s3 {s3_path}")
            
            # message = json.dumps(metadata)
            # self.rabbit.send('portal.request', 'portal.request.se', message)
            # self.log.success(f"success send metadata to rabbitmq {id}")
                
                
                