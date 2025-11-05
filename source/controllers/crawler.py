import json
import hashlib
import os
import re
import traceback

import requests
import urllib.parse
from s3 import S3

from slugify import slugify
from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
from controllers import Controllers
from helpers.metadata import Metadata
from rabbitmq.rabbitmq import RabbitMQ
from urllib.parse import urlparse



class DEAGov(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.base_url = "https://www.dea.gov"

    async def _get_link(self):
        async with AsyncSession(impersonate="chrome") as s:

            try:
                page = 0
                while True:
                    print(page)
                    url = f"{self.base_url}/fugitives/all"
                    response = await s.get(f'{url}',
                                           params={
                                               'page':page
                                           },
                                           timeout=30,
                                           proxies=self.get_proxy())
                    response.raise_for_status()
                    soup = BeautifulSoup(response.text, 'html.parser')
                    get_link = [a.get('href') for a in soup.select('h3.teaser__heading a')]

                    if  not get_link:
                        break

                    for link in get_link:
                        # print(f'{self.base_url}{link}')
                        yield f'{self.base_url}{link}'

                    page+=1

            except Exception as e:
                self.log.error(f"Error : {e}")
                # return {"error": str(e)}


    async def extract(self,path:str):
        try:
            async for link in self._get_link():

                async with AsyncSession(impersonate="chrome") as s:
                    try:
                        response = await s.get(f'{link}', timeout=30,proxies=self.get_proxy())
                        response.raise_for_status()
                        soup = BeautifulSoup(response.text, 'html.parser')

                        fugitive_title = soup.select_one('h2.fugitive__title').text

                        alias = None
                        about_case = None
                        details = {}

                        for meta in soup.select('div.fugitive__content div.meta'):
                            heading = meta.select_one("h3.meta__heading")
                            value = meta.select_one("div.meta__value")

                            if not heading or not value:
                                continue

                            heading_text = heading.get_text(strip=True)
                            value_text = value.get_text(" ", strip=True)

                            if "AKA" in heading_text.upper():
                                alias = [v.strip() for v in value_text.split(",")]
                            elif "WANTED FOR THE FOLLOWING ALLEGED FEDERAL VIOLATIONS" in heading_text.upper():
                                about_case = value_text

                        table = soup.select_one("table")
                        if table:
                            for row in table.select("tbody tr"):
                                cols = row.select("td")
                                if len(cols) >= 2:
                                    key = cols[0].get_text(strip=True)
                                    value = cols[1].get_text(" ", strip=True)
                                    details[key] = value

                        if not alias:
                            alias = []
                        if not about_case:
                            about_case = ""
                        if not details:
                            details = {}

                        image_elements = soup.select('div.fugitive__image img')
                        image = [f"{self.base_url}{img.get('src')}" for img in image_elements] if image_elements else []


                        data = {
                            'link':f'{link}',
                            'fugitive_title':fugitive_title,
                            'image':image,
                            'alias':alias,
                            'about_case':about_case,
                            'detail':details
                        }

                        slug = slugify(data.get('fugitive_title'))
                        hash_part = hashlib.md5(data.get('fugitive_title').encode()).hexdigest()[:6]
                        file_name = f"{slug}-{hash_part}"
                        s3_path = f'{path}{file_name}.json'

                        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
                        self.log.success(f"success upload data to s3 {path}")
                        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                        #     json.dump(data, f, indent=2, ensure_ascii=False)
                        # self.log.success(f"success get data {file_name}")
                        # file_size = os.path.getsize(s3_path)

                        yield data,s3_path,file_size, file_name

                    except Exception as e:
                        traceback.print_exc()
                        self.log.error(f"Error : {e}")
                        # yield {"error": str(e)}

        except KeyboardInterrupt:
            print("Process interrupted")
        except Exception as e:
            print(f"Unexpected error: {e}")

    async def main(self):
        async for data,s3_path,file_size,file_name in self.extract("s3://datalake/data/descriptive/dea_gov/most_wanted/"):
            domain = urlparse(data.get('link')).netloc

            metadata = self.metadata.generate(
                link=data.get('link'),
                tags=[domain, 'deskriptif', 'lembaga international'],
                source=domain,
                title="Most Wanted",
                category="Crime",
                path_data=s3_path,
                path=[s3_path],
                region='International',
                level='Negara',
                schedule_interval='yearly',
                crawl_method='Html Scraping',
                content_type=['json'],
                file_size=file_size
            )

            # with open(f"metadata/{file_name}.json", "w", encoding="utf-8") as f:
            #     json.dump(metadata, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            message = json.dumps(metadata)
            self.rabbit.send('portal.request', 'portal.request.se', message)
            self.log.success(f"success send metadata to rabbitmq {file_name}")