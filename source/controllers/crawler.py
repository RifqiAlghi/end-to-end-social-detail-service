import json
import re
import os
import hashlib
import requests
import base64
from s3 import S3

from slugify import slugify
from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
from controllers import Controllers
from helpers.metadata import Metadata
from rabbitmq.rabbitmq import RabbitMQ
from urllib.parse import urlparse
from datetime import datetime



class IrmctOrg(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = 'https://www.irmct.org'
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.token = self.config.get('telegram','TOKEN')
        self.chat_id = self.config.get('telegram','CHAT_ID')

    def send_telegram_alert(self,message: str):
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(url, data=payload)
        if response.status_code == 200:
            self.log.success("✅ Alert terkirim ke Telegram")
        else:
            self.log.error("❌ Gagal kirim:", response.text)

    async def _get_link(self):
        async with AsyncSession(impersonate="chrome") as s:

            cookies = {
                '_gid': 'GA1.2.542483332.1761128666',
                '_ga': 'GA1.1.1311358502.1759980928',
                '_ga_4QFEG6Z1SF': 'GS2.1.s1761128665$o1$g1$t1761128687$j38$l0$h0',
                '_ga_1CKT0BYYS6': 'GS2.1.s1761127715$o5$g1$t1761129092$j60$l0$h0',
            }

            try:
                response = await s.get(f'{self.base_url}/en/cases', cookies=cookies, timeout=30)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')
                get_link = [a.get('href') for a in soup.select('div.view-content div[class="case-item"] h5 a')]
                return get_link

            except Exception as e:
                self.log.error(f"Error : {e}")
                return {"error": str(e)}


    async def extract(self,path:str):
        try:
            alert = f'== Log Report Bloomberg market Data ==\n\n'
            links = await self._get_link()

            for link in links:
                async with AsyncSession(impersonate="chrome") as s:

                    cookies = {
                        '_gid': 'GA1.2.542483332.1761128666',
                        '_ga_4QFEG6Z1SF': 'GS2.1.s1761190571$o2$g1$t1761191382$j57$l0$h0',
                        '_ga': 'GA1.1.1311358502.1759980928',
                        '_ga_1CKT0BYYS6': 'GS2.1.s1761190803$o8$g1$t1761194042$j31$l0$h0',
                    }

                    try:
                        response = await s.get(f'{self.base_url}{link}', cookies=cookies, timeout=30)
                        response.raise_for_status()
                        soup = BeautifulSoup(response.text, 'html.parser')

                        accused_name = soup.select_one('div[class="region region-content"] h1[class="page-header"] span').text

                        case_status = soup.select_one('div[class*="field field--name-field-case-status"]')
                        case_status = case_status.get_text(strip=True) if case_status else "Not completed"

                        image_elements = soup.select('div[class*="field field--name-field-accused-photograph"] figure img')
                        figcaption_elements = soup.select('div[class*="field field--name-field-accused-photograph"] figure figcaption')

                        image = [f"{self.base_url}{img.get('src')}" for img in image_elements] if image_elements else []
                        figcaption = [fig.text.strip() for fig in figcaption_elements] if figcaption_elements else []

                        photos = [
                            {'url': url, 'caption': figcaption[i] if i < len(figcaption) else None}
                            for i, url in enumerate(image)
                        ]

                        # Kalau kamu ingin minimal hasilnya tetap punya field
                        if not photos:
                            photos = [{'url': None, 'caption': None}]

                        case_information = soup.select_one('div[class*="field field--name-field-case-information"]')
                        case_information = case_information.get_text(strip=True) if case_information else None

                        case_information_sheet = soup.select_one('div[class*="field field--name-field-case-information-sheet"] a')
                        case_information_sheet = case_information_sheet.get('href') if case_information_sheet else None

                        selected_documents = soup.select_one('div[class*="field field--name-field-case-ucr-link"] a')
                        selected_documents = selected_documents.get('href') if selected_documents else None

                        data = {
                            'link':f'{self.base_url}{link}',
                            'accused_name':accused_name,
                            'case_status':case_status,
                            'image':photos,
                            'case_information':case_information,
                            'case_information_sheet':case_information_sheet,
                            'selected_documents': selected_documents
                        }

                        slug = slugify(data.get('accused_name'))
                        hash_part = hashlib.md5(data.get('accused_name').encode()).hexdigest()[:6]
                        file_name = f"{slug}-{hash_part}"
                        s3_path = f'{path}{file_name}.json'

                        if data.get('selected_documents'):
                            if re.search('(/case/)(.*)',data.get('selected_documents')):
                                get_code_pattern = re.search('(/case/)(.*)',data.get('selected_documents')).group(2)
                                split_code = get_code_pattern.split('#')

                                params = {
                                    'CaseNumber': f'{split_code[0]}',
                                    'Lang': f'{split_code[1]}',
                                }

                                try:
                                    response = requests.get('https://ucr.irmct.org/api/Summary/ByCaseDocsByLang', params=params)
                                    data_ = response.json().get('data')
                                    data_docs = json.loads(data_)

                                    data['selected_documents'] = data_docs

                                    S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
                                    self.log.success(f"success upload data to s3 {path}")
                                    file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                                    # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                                    #     json.dump(data, f, indent=2, ensure_ascii=False)
                                    # self.log.success(f"success get data {id}")
                                    # file_size = os.path.getsize(s3_path)

                                    yield data,s3_path,file_size,file_name
                                    # print(json.dumps(data, indent=2))

                                except Exception as e:
                                    self.log.error(f"Error : {e}")
                                    # yield {"error": str(e)}

                            else:
                                S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
                                self.log.success(f"success upload data to s3 {path}")
                                file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                                # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                                #     json.dump(data, f, indent=2, ensure_ascii=False)
                                # self.log.success(f"success get data {id}")
                                # file_size = os.path.getsize(s3_path)

                                yield data,s3_path,file_size, file_name
                                # print(json.dumps(data, indent=2))
                        else:
                            S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
                            self.log.success(f"success upload data to s3 {path}")
                            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))
                            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                            #     json.dump(data, f, indent=2, ensure_ascii=False)
                            # self.log.success(f"success get data {id}")
                            # file_size = os.path.getsize(s3_path)

                            yield data,s3_path,file_size, file_name
                            # print(json.dumps(data, indent=2))

                    except Exception as e:
                        self.log.error(f"Error : {e}")
                        # yield {"error": str(e)}

        except KeyboardInterrupt:
            print("Process interrupted")
        except Exception as e:
            print(f"Unexpected error: {e}")

    async def main(self):
        async for data,s3_path,file_size,file_name in self.extract("s3://datalake/data/descriptive/irmct/cases/"):
            domain = urlparse(data.get('link')).netloc

            metadata = self.metadata.generate(
                link=data.get('link'),
                tags=[domain, 'deskriptif', 'lembaga international'],
                source=domain,
                title="Criminal cases and court proceedings",
                category="Crime",
                path_data=s3_path,
                path=[s3_path],
                region='Global',
                level='International',
                schedule_interval='yearly',
                crawl_method='Api & Html Scraping',
                content_type=['json'],
                file_size=file_size
            )

            message = json.dumps(metadata)
            self.rabbit.send('portal.request', 'portal.request.se', message)
            self.log.success(f"success send metadata to rabbitmq {file_name}")

            print(json.dumps(metadata,indent=3))
            # quit()