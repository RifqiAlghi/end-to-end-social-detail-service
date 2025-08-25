import re
import json
import hashlib
from dataclasses import replace

import aiohttp
import asyncio
import os
import curl_cffi
import requests
import base64

from bs4 import BeautifulSoup
from typing import Any, Dict
from curl_cffi.requests import AsyncSession
from curl_cffi.requests import Session
from controllers import Controllers
from redis import Redis
from helpers.metadata import Metadata
from s3 import S3
from rabbitmq.rabbitmq import RabbitMQ
# from controllers.notification.message_bot import MessageBot
from urllib.parse import urlparse
from datetime import datetime



class RumaID(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.redis = Redis(host=self.config.get('ssdb', 'host'), port=6379, db=8)
        self.url_api = 'https://ruma.id/api/projects'
        self.base_url = 'https://ruma.id/property'
        self.delay_detail = 1
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        # self.bot = MessageBot()

    async def fetch_api(self, page):
        async with AsyncSession(impersonate="chrome") as s:
            headers = {
                'accept': '*/*',
                'accept-language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
                'content-type': 'application/json',
                'origin': 'https://ruma.id',
                'referer': f'https://ruma.id/propertys/find?area=all&type=&range_price=&page={page}',
            }
            s.headers.update(headers)

            params = {'page': str(page)}
            json_data = {
                'location': '',
                'type': '',
                'priceRange': '',
                'company': '',
                'page': page,
            }

            try:
                response = await s.post('https://ruma.id/api/projects', params=params, json=json_data, timeout=30)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                self.log.error(f"Error on page {page}: {e}")
                return {"error": str(e), "page": page}

    async def fetch_detail_data(self,id,url):
        async with AsyncSession(impersonate="chrome") as s:
            headers = {
                'accept': '*/*',
                'accept-language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
                'content-type': 'application/json',
                'origin': 'https://ruma.id',
                'referer': f'{url}',
               }
            s.headers.update(headers)

            json_data = {
                'productID': f'{id}',
            }

            try:
                response = await s.post('https://ruma.id/api/project', headers=headers, json=json_data,timeout=30)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                self.log.error(f"Error on id {id}: {e}")
                return {"error": str(e), "id": id}

    async def main(self):
        page = 1
        while True:
            try:
                raw_data: Dict[str, Any] = await self.fetch_api(page)
                datas = raw_data['data']['data']
                if datas:
                    data_ke = 1
                    for data in datas:
                        self.log.info(f'page : {page}, data ke : {data_ke}')

                        id = data.get("id")
                        # component url
                        seocity = data.get("SEOcity")
                        seodistric = data.get("SEOdistric")
                        name = data.get("name")
                        encoded_id = base64.b64encode(str(id).encode()).decode()
                        url = f'{self.base_url}/{seocity}/{seodistric}/{name.replace(" ", "-").lower()}-{encoded_id}'

                        detail = await self.fetch_detail_data(id=id,url=url)

                        # with open(f"download/{id}.json", "w", encoding="utf-8") as f:
                        #     json.dump(detail, f, indent=2, ensure_ascii=False)
                        # self.log.success(f"success get data {id}")

                        # file_size = os.path.getsize(f"download/{id}.json")
                        domain = urlparse(self.base_url).netloc
                        s3_path = f"s3://datalake/data/descriptive/ruma/data/{id}.json"
                        s3_path_meta = f"s3://datalake/data/descriptive/ruma/metadata/{id}.json"
                        S3.upload_json(s3_path.replace("s3://datalake/", ""), detail)
                        self.log.success(f"success upload to s3 {s3_path}")
                        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))
                        # print(file_size)
                        metadata = self.metadata.generate(
                            link=url,
                            tags=[domain, 'deskriptif', 'swasta'],
                            source=domain,
                            title="Jual Beli Properti Rumah",
                            category="Properti",
                            sub_category="Dijual",
                            description=data.get("description"),
                            path_data=s3_path,
                            path=[s3_path, s3_path_meta],
                            region='indonesia',
                            level='national',
                            schedule_interval='one_time',
                            crawl_method='API',
                            content_type=['json'],
                            file_size=file_size
                        )

                        S3.upload_json(s3_path_meta.replace("s3://datalake/", ""), metadata)
                        self.log.success(f"success upload to s3 {s3_path_meta}")
                        #
                        # message = json.dumps(metadata)
                        # self.rabbit.send('portal.request', 'portal.request.se', message)
                        # self.log.success(f"success send metadata to rabbitmq {id}")

                        # with open(f"metadata/{id}.json", "w", encoding="utf-8") as f:
                        #     json.dump(metadata, f, indent=2, ensure_ascii=False)
                        # self.log.success(f"success get metadata {id}")

                        # print(json.dumps(metadata,indent=3))
                        data_ke += 1
                        # quit()
                else:
                    self.log.info(f'Data selesai diambil')
                    break
                page += 1
            except KeyboardInterrupt:
                print("Process interrupted")
            except Exception as e:
                print(f"Unexpected error: {e}")

    # async def main(self):
    #     page = 1
    #     while True:
    #         try:
    #             raw_data:Dict[str, Any] = await self.fetch_api(page)
    #             datas = raw_data['data']['data']
    #             if datas:
    #                 data_ke = 1
    #                 for data in datas:
    #                     self.log.info(f'page : {page}, data ke : {data_ke}')
    #
    #                     id = data.get("id")
    #
    #                     # component url
    #                     seocity = data.get("SEOcity")
    #                     seodistric = data.get("SEOdistric")
    #                     name = data.get("name")
    #                     encoded_id = base64.b64encode(str(id).encode()).decode()
    #                     url = f'{self.base_url}/{seocity}/{seodistric}/{name.replace(" ","-").lower()}-{encoded_id}'
    #
    #                     with open(f"download/{id}.json", "w", encoding="utf-8") as f:
    #                         json.dump(data, f, indent=2, ensure_ascii=False)
    #                     self.log.success(f"success get data {id}")
    #
    #                     file_size = os.path.getsize(f"download/{id}.json")
    #                     domain = urlparse(self.base_url).netloc
    #                     s3_path = f"s3://datalake/data/descriptive/ruma/data/{id}.json"
    #                     s3_path_meta = f"s3://datalake/data/descriptive/ruma/metadata/{id}.json"
    #                     # S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
    #                     # self.log.success(f"success upload to s3 {s3_path}")
    #                     # file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))
    #
    #                     metadata = self.metadata.generate(
    #                                 link=url,
    #                                 tags=[domain, 'deskriptif', 'swasta'],
    #                                 source=domain,
    #                                 title="Jual Beli Properti Rumah",
    #                                 category="Properti",
    #                                 sub_category="Dijual",
    #                                 description=data.get("description"),
    #                                 path_data=s3_path,
    #                                 path=[s3_path,s3_path_meta],
    #                                 region='indonesia',
    #                                 level='national',
    #                                 schedule_interval='one_time',
    #                                 crawl_method='API',
    #                                 content_type=['json'],
    #                                 file_size=file_size
    #                             )
    #
    #                     # S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
    #                     # self.log.success(f"success upload to s3 {s3_path}")
    #                     #
    #                     # message = json.dumps(metadata)
    #                     # self.rabbit.send('portal.request', 'portal.request.se', message)
    #                     # self.log.success(f"success send metadata to rabbitmq {id}")
    #
    #                     with open(f"metadata/{id}.json", "w", encoding="utf-8") as f:
    #                         json.dump(metadata, f, indent=2, ensure_ascii=False)
    #                     self.log.success(f"success get metadata {id}")
    #
    #                     # print(json.dumps(metadata,indent=3))
    #                     data_ke+=1
    #                     quit()
    #             else:
    #                 self.log.info(f'Data selesai diambil')
    #                 break
    #             page+=1
    #         except KeyboardInterrupt:
    #             print("Process interrupted")
    #         except Exception as e:
    #             print(f"Unexpected error: {e}")


