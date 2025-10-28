import json
import hashlib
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



class FBIGov(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.token = "229345dee79e4b6683c870425e662780319bc650989"
        # self.token_tele = self.config.get('telegram','TOKEN')
        # self.chat_id = self.config.get('telegram','CHAT_ID')

    # def send_telegram_alert(self,message: str):
    #     url = f"https://api.telegram.org/bot{self.token}/sendMessage"
    #     payload = {
    #         "chat_id": self.chat_id,
    #         "text": message,
    #         "parse_mode": "HTML"
    #     }
    #     response = requests.post(url, data=payload)
    #     if response.status_code == 200:
    #         self.log.success("✅ Alert terkirim ke Telegram")
    #     else:
    #         self.log.error("❌ Gagal kirim:", response.text)

    async def _get_link(self):
        async with AsyncSession(impersonate="chrome") as s:

            try:
                page = 0
                while True:
                    page+=1
                    target_url = urllib.parse.quote(f'https://www.fbi.gov/wanted/terrorism/@@castle.cms.querylisting/55d8265003c84ff2a7688d7acd8ebd5a?display_fields=%28%27image%27%2C%29&available_tags=%28u%27Most+Wanted+Terrorists%27%2C+u%27Seeking+Information+-+Terrorism%27%2C+u%27Domestic+Terrorism%27%29&display_type=wanted-feature-grid&sort_on=modified&limit=40&query.i:records=portal_type&query.o:records=plone.app.querystring.operation.selection.any&query.v:records=%5Bu%27Person%27%5D&query.i:records=Subject&query.o:records=plone.app.querystring.operation.selection.any&query.v:records=%5Bu%27Domestic+Terrorism%27%2C+u%27Most+Wanted+Terrorists%27%2C+u%27Seeking+Information+-+Terrorism%27%5D&query.i:records=review_state&query.o:records=plone.app.querystring.operation.selection.any&query.v:records=%5Bu%27published%27%5D&_layouteditor=true&page={page}')
                    url = "http://api.scrape.do/?token={}&url={}".format(self.token, target_url)
                    response = await s.get(f'{url}', timeout=30)
                    response.raise_for_status()
                    # print(response.text)
                    soup = BeautifulSoup(response.text, 'html.parser')
                    get_link = [a.get('href') for a in soup.select('li[class="portal-type-person castle-grid-block-item"] p[class="name"] a')]

                    if  not get_link:
                        break

                    for link in get_link:
                        yield link
                    # print(get_link)
                    # yield get_link

            except Exception as e:
                self.log.error(f"Error : {e}")
                # return {"error": str(e)}


    async def extract(self,path):
        try:
            async for link in self._get_link():
                async with AsyncSession(impersonate="chrome") as s:

                    try:
                        target_url = urllib.parse.quote(link)
                        url = "http://api.scrape.do/?token={}&url={}".format(self.token, target_url)
                        response = await s.get(f'{url}', timeout=30)
                        response.raise_for_status()
                        soup = BeautifulSoup(response.text, 'html.parser')

                        accused_name = soup.select_one('h1[class="documentFirstHeading"]').text

                        summary_element = soup.select_one('p[class="summary"]')
                        summary = summary_element.get_text(strip=True) if summary_element else None

                        image_elements = soup.select('div[class="wanted-person-images"] div[class="lightbox-content"] img')
                        image = [f"{img.get('src')}" for img in image_elements] if image_elements else []

                        poster_element = soup.select_one('div[class*="col-md-4 wanted-person-poster"] p a')
                        poster = poster_element.get('href')  if poster_element else None

                        video_element = soup.select('div[class="wanted-person-videos"] iframe')
                        video = [vid.get('src') for vid in video_element] if video_element else []

                        audio_element = soup.select_one('div[class="wanted-person-audios"] h3 a')
                        audio = audio_element.get('href') if audio_element else None

                        aliases_element = soup.select_one('div.wanted-person-aliases p')

                        if aliases_element:
                            raw_aliases = aliases_element.get_text(strip=True)
                            aliases = [alias.strip().strip('"') for alias in raw_aliases.split(",")]
                        else:
                            aliases = None

                        description_element = soup.select_one('div[class="wanted-person-description"] table[class="table table-striped wanted-person-description"]')
                        if description_element is None:
                            result = {}
                        else:
                            result = {}
                            for row in description_element.select("tr"):
                                cells = row.select("td")
                                if len(cells) >= 2:  # pastikan tiap baris punya 2 kolom
                                    key = cells[0].get_text(strip=True)
                                    value = cells[1].get_text(strip=True)
                                    result[key] = value

                        reward_element = soup.select_one('div[class="wanted-person-reward"] p')
                        reward = reward_element.text if reward_element else None

                        remark_element = soup.select_one('div[class="wanted-person-remarks"] p')
                        remark = remark_element.text if remark_element else None

                        caution_element = soup.select_one('div[class="wanted-person-caution"] p')
                        caution = caution_element.get_text(strip=True) if caution_element else None

                        warning_panel_element = soup.select_one('h3[class="wanted-person-warning panel"]')
                        warning_panel = warning_panel_element.get_text(strip=True) if warning_panel_element else None

                        submit_element = soup.select_one('div[class="wanted-person-submit"]')
                        submit = submit_element.get_text(strip=True) if submit_element else None

                        detail_element = soup.select_one('div[class="wanted-person-details"] p')
                        detail = detail_element.get_text(strip=True) if detail_element else None

                        data = {
                            'link':f'{link}',
                            'accused_name':accused_name,
                            'summary':summary,
                            'image':image,
                            'poster':poster,
                            'vidio':video,
                            'audio':audio,
                            'aliases':aliases,
                            'description': result,
                            'detail':detail,
                            'reward':reward,
                            'remark':remark,
                            'caution':caution,
                            'warning_panel':warning_panel,
                            'submit':submit
                        }

                        # print(json.dumps(data,indent=3))
                        # quit()

                        slug = slugify(data.get('accused_name'))
                        hash_part = hashlib.md5(data.get('accused_name').encode()).hexdigest()[:6]
                        file_name = f"{slug}-{hash_part}"
                        s3_path = f'{path}{file_name}.json'

                        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
                        self.log.success(f"success upload data to s3 {path}")
                        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                        # # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                        # #     json.dump(data, f, indent=2, ensure_ascii=False)
                        # # self.log.success(f"success get data {id}")
                        # # file_size = os.path.getsize(s3_path)
                        #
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
        async for data,s3_path,file_size,file_name in self.extract("s3://datalake/data/descriptive/fbi_gov/wanted/"):
            domain = urlparse(data.get('link')).netloc

            metadata = self.metadata.generate(
                link=data.get('link'),
                tags=[domain, 'deskriptif', 'lembaga international'],
                source=domain,
                title="FBI Most Wanted",
                category="Crime",
                sub_category='Terrorism',
                path_data=s3_path,
                path=[s3_path],
                region='Global',
                level='International',
                schedule_interval='yearly',
                crawl_method='Html Scraping',
                content_type=['json'],
                file_size=file_size
            )

            # with open(f"metadata/{file_name}.json", "w", encoding="utf-8") as f:
            #     json.dump(metadata, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # quit()
            # file_size = os.path.getsize(s3_path)
            message = json.dumps(metadata)
            self.rabbit.send('portal.request', 'portal.request.se', message)
            self.log.success(f"success send metadata to rabbitmq {file_name}")
            # quit()
            # print(json.dumps(metadata,indent=3))
            # print(json.dumps(data,indent=3))
            #
            # quit()