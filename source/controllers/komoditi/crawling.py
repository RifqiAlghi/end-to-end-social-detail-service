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
import time
import hashlib
import aiohttp
import asyncio

class Komoditi(Controllers):
    # WILAYAH = {
    #     "Bangka" : "BGK",
    #     "Brebes" : "BRB",
    #     "Cianjur": "CJR",
    #     "Jambi": "JBI",
    #     "Kendari": "KRI",
    #     "Kuantan Singingi": "KSG",
    #     "Malang": "MLG",
    #     "Subang": "SBG",
    #     "Sumatera Selatan": "GPK",
    #     "Tasikmalaya": "TSK"
    # }
    
    # KOMODITI = {
    #     "Bawang Merah" : "BWGMRH",
    #     "Gabah" : "K0010",
    #     "Jagung" : "K0002",
    #     "Kakao" : "K0001",
    #     "Karet" : "K0009",
    #     "Karet Bokar" : "K2021",
    #     "Kelapa Sawit" : "K0027",
    #     "Kopi Robusta" : "K0006",
    #     "Kopi Spesial" : "K0019",
    #     "Lada Putih" : "K023",
    #     "Tembakau Boyolali" : "K2401A",
    #     "Tembakau Burley" : "K2401C",
    #     "Tembakau Kasturi" : "K2401B"
    # }
    
    KOMODITI = {
        "BWGMRH" : "BRB",
        "K0010" : "CJR",
        "K0002" : "TSK",
        "K0001" : "KRI",
        "K0009" : "JBI",
        "K2021" : "KSG",
        "K0027" : "GPK",
        "K0006" : "SBG",
        "K0019" : "SBG",
        "K023" : "BGK",
        "K2401A" : "MLG",
        "K2401C" : "MLG",
        "K2401B" : "MLG"
    }
    
    NAMA_W = {
        "BRB": "Brebes",
        "CJR": "Cianjur",
        "TSK": "Tasikmalaya",
        "KRI": "Kuningan",
        "JBI": "Jember",
        "KSG": "Kuning Segar",
        "GPK": "Sumatera Selatan",
        "SBG": "Subang",
        "BGK": "Bangka",
        "MLG": "Malang"
    }

    
    NAMA_K = {
        "BWGMRH": "Bawang Merah",
        "K0010": "Gabah",
        "K0002": "Jagung",
        "K0001": "Kakao",
        "K0009": "Karet",
        "K2021": "Karet Bokar",
        "K0027": "Kelapa Sawit",
        "K0006": "Kopi Robusta",
        "K0019": "Kopi Spesial",
        "K023": "Lada Putih",
        "K2401A": "Tembakau Boyolali",
        "K2401C": "Tembakau Burley",
        "K2401B": "Tembakau Kasturi",
    }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.redis = Redis(host=self.config.get('ssdb', 'host'), port=6379, db=8)
        self.requests = requests.Session()
        self.base_url = 'https://infoharga.bappebti.go.id/harga_komoditi_petani/'
        self.delay_detail = 1
        
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.bot = MessageBot()
    
    
    def get_komoditi(self, k, w):
        try:
            cookies = {
                'PHP': 'vssmEPktBtP7pKBLmWUL0JkRe%2BeefqF5A1oINVxF9d895DKMDOq0Dkyc1k9Gi0zTyFvg%2FyCiXk99qlo%2F9fqx5UTpbOxsVMev3NiKw6nsh2WMe5F%2F9%2FN3ZwBe3Xwn7mf5SNaAJJJiofk4YOK4D6A8Urg7jrhLuNKa7X1glvx1xnQpvaK528CFsUYfvzWFbphsyflQBpCEhOlYXM%2Bu42nd6CVmSydxSpVK%2B6BxNF1FKZ5gd90jewbMsbvGRu5HsvV%2FX1q5IK2nILF%2B3r%2F%2B%2FK3k4ZUXS%2FWzmF0QA5d7ingaxLg1EX2c8TzxCSuRGS%2BvYKj47xKPkA1xKMTVIBYCwhuD16xuKSGFcBxaoByGyiYE%2Bx9WfQ2OL6wET%2BFX6jPUEWBhzNachnbrtAmcBdu2ESonEhgo9wIG7trmU2Km2yWFFPs%3D',
                '_ga': 'GA1.1.361724304.1754379633',
                '_ga_ME97N69YYJ': 'GS2.1.s1754379632$o1$g1$t1754379676$j16$l0$h0',
            }

            headers = {
                'accept': 'application/json, text/javascript, */*; q=0.01',
                'accept-language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
                'content-type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'origin': 'https://infoharga.bappebti.go.id',
                'priority': 'u=1, i',
                'referer': 'https://infoharga.bappebti.go.id/harga_komoditi_petani/?wilayah=&komoditi=K0027',
                'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Linux"',
                'sec-fetch-dest': 'empty',
                'sec-fetch-mode': 'cors',
                'sec-fetch-site': 'same-origin',
                'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
                'x-requested-with': 'XMLHttpRequest',
                # 'cookie': 'PHP=vssmEPktBtP7pKBLmWUL0JkRe%2BeefqF5A1oINVxF9d895DKMDOq0Dkyc1k9Gi0zTyFvg%2FyCiXk99qlo%2F9fqx5UTpbOxsVMev3NiKw6nsh2WMe5F%2F9%2FN3ZwBe3Xwn7mf5SNaAJJJiofk4YOK4D6A8Urg7jrhLuNKa7X1glvx1xnQpvaK528CFsUYfvzWFbphsyflQBpCEhOlYXM%2Bu42nd6CVmSydxSpVK%2B6BxNF1FKZ5gd90jewbMsbvGRu5HsvV%2FX1q5IK2nILF%2B3r%2F%2B%2FK3k4ZUXS%2FWzmF0QA5d7ingaxLg1EX2c8TzxCSuRGS%2BvYKj47xKPkA1xKMTVIBYCwhuD16xuKSGFcBxaoByGyiYE%2Bx9WfQ2OL6wET%2BFX6jPUEWBhzNachnbrtAmcBdu2ESonEhgo9wIG7trmU2Km2yWFFPs%3D; _ga=GA1.1.361724304.1754379633; _ga_ME97N69YYJ=GS2.1.s1754379632$o1$g1$t1754379676$j16$l0$h0',
            }
        
            self.requests.headers.update(headers)
            self.requests.cookies.update(cookies)
            
            data = {
                'k': k,
                'w': w,
            }
            
            response = self.requests.post('https://infoharga.bappebti.go.id/harga_komoditi_petani/getDataTableKomoditiPetaniForModal', data=data)
            res_json = response.json()
            if response.status_code == 200:
                res_json = response.json()
                data = res_json.get('data_all_komoditi', [])
                result = [
                    {**{k: v for k, v in item.items() if k != "datt"}, "date": item.get("datt")}
                    for item in data
                ]
            else:
                self.log.error(f"Gagal request: {response.status_code}")
                result = []
            time.sleep(1)
            return result
            
        except Exception as e:
            self.log.error(f"⚠️ Gagal mengambil data komoditi: {e}")
            return []
        
    
    
    async def main(self):
        os.makedirs("downloads", exist_ok=True)
        for k, w in Komoditi.KOMODITI.items():
                self.log.info(f"🔎 Mulai mengambil data komoditi {k} di wilayah {w}")
                data = self.get_komoditi(k, w)
                nama_k = Komoditi.NAMA_K.get(k, k)
                nama_w = Komoditi.NAMA_W.get(w, w)
                
                combine_data = {
                    'nama_komoditi': nama_k,
                    'wilayah': nama_w,
                    'data': data
                }
                
                
                if not data:
                    self.log.warning(f"⚠️ Tidak ada data komoditi {k} di wilayah {w}")
                    continue
                
                file_name = f"{Komoditi.NAMA_K.get(k, k).replace(' ', '_').lower()}-{Komoditi.NAMA_W.get(w, w).replace(' ', '_').lower()}.json"
                # file_path = os.path.join("downloads", file_name)
                
                domain = urlparse(self.base_url).netloc
            
                # with open(file_path, "w") as f:
                #     json.dump(combine_data, f, indent=2)
                # self.log.success(f"✅ Berhasil mengambil data komoditi {k} di wilayah {w}")
                
                s3_path = f"s3://datalake/data/statistics/bapeppti/harga_komoditi_petani/data/{file_name}"
                s3_path_meta = f"s3://datalake/data/statistics/bapeppti/harga_komoditi_petani/metadata/{file_name}"
                
                # file_size = os.path.getsize(file_path)
                
                S3.upload_json(s3_path.replace("s3://datalake/", ""), combine_data)
                self.log.success(f"success upload data to s3 {s3_path}")
                
                file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))
        
                metadata = self.metadata.generate(
                    link= self.base_url,
                    tags=[domain, 'statistik', 'kementerian'],
                    source=domain,
                    title="Harga Komoditi Ditingkat Petani",
                    category="Pertanian",
                    sub_category="Komoditi",
                    path_data = s3_path,
                    path = [s3_path, s3_path_meta],
                    region = 'indonesia',
                    level = 'national',
                    schedule_interval = 'daily',
                    crawl_method = 'API',
                    content_type = ['json'],
                    file_size = file_size
                )
                
                
                S3.upload_json(s3_path_meta.replace("s3://datalake/", ""), metadata)
                self.log.success(f"success upload metadata to s3 {s3_path_meta}")
                
                message = json.dumps(metadata)
                self.rabbit.send('portal.request', 'portal.request.se', message)
                self.log.success(f"success send metadata to rabbitmq {file_name}")
                
                message_bot = f'Success send to S3 {file_name}'
                        
                self.bot.send_notif(metadata['source'], 4888, message_bot, s3_path, "Pertanian")
                
                # with open(f"metadata/{Komoditi.NAMA_K.get(k, k).replace(' ', '_').lower()}-{Komoditi.NAMA_W.get(w, w).replace(' ', '_').lower()}.json", "w") as f:
                #     json.dump(metadata, f, indent=2)
                # self.log.success(f"✅ Berhasil membuat metadata komoditi {k} di wilayah {w}")
                
                
            
        
                