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

            cookies = {
                '__cf_bm': 'ZWbRsJ0DpoYaL0xmZ6rwY7AJAte7XgNYpHBbzi09ysQ-1761294916-1.0.1.1-ILAQGby90zNZr4W5LSIy5CPFUF.zB9We_3va9HPxjsgUEsjVDR3sxsd9KN1FMSPTYgvmDWyr3C2TdagQQVX1TxkyzhFbfienAxwSRneb62w',
                '_cfuvid': 'P4rV1KRG7rMhZeFxVrkEyS.6zCBe7RMgMCOYYaWcvZw-1761294916617-0.0.1.1-604800000',
                '__castle_fv__': 'shown',
                '_ga': 'GA1.1.1686420863.1761294918',
                'cf_clearance': 'lbnwPGNiNnZe2yvUSNVAtxZX0TXHVHPrqArP2Ajszqk-1761294917-1.2.1.1-YL6htMUSSCoQ297P8.T_1_fgLONb9ZJ9v6nU6_ATOxeyql0gcWjcJcIaNUA3M6flPDAGn1H93eRT_pv3fGTaJtAPdSFe34EmuelZuMQPR15zUTLo3ZAseP2mrxwsv2jGs4nZrVUImWVw3n5Y57Cuu4TF.TTjLEge8R3OLuAkKBz0tAmGGbTUc8qFOTH.NHAn5K5CJYnk8E4kgKmI_wNQM2mcv25Bvh_twc_C_W2OpyI',
                '__cf_bm': 'doRa6SdQ4EBsMh3m7.m71Go21g3ji_sfolayM7clWAA-1761294917.1657238-1.0.1.1-OekPEXGqdAh0.SnwCpWstZir8JPA5ACiT5CxY3y1mac8Jr4V2qfJeEsUKbD.ehCJ9UrhbahCHJYFHacpEjVMoku61ZuB29_4DcV9_NwIHaYJJHoABxmR8S.H8hw9Vt4u',
                'sticky-footer': 'no-animation',
                '_ga_DBEM2FVVRF': 'GS2.1.s1761294917$o1$g1$t1761295016$j28$l0$h0',
                '_ga_CSLL4ZEK4L': 'GS2.1.s1761294917$o1$g1$t1761295016$j28$l0$h0',
            }

            try:
                target_url = urllib.parse.quote("https://www.fbi.gov/wanted/topten")
                url = "http://api.scrape.do/?token={}&url={}".format(self.token, target_url)
                response = await s.get(f'{url}', cookies=cookies, timeout=30)
                response.raise_for_status()
                # print(response.text)
                soup = BeautifulSoup(response.text, 'html.parser')
                get_link = [a.get('href') for a in soup.select('h3[class="title"] a')]
                # print(get_link)
                return get_link

            except Exception as e:
                self.log.error(f"Error : {e}")
                return {"error": str(e)}


    async def extract(self,path:str):
        try:
            links = await self._get_link()

            for link in links:
                async with AsyncSession(impersonate="chrome") as s:

                    cookies = {
                        '_cfuvid': 'P4rV1KRG7rMhZeFxVrkEyS.6zCBe7RMgMCOYYaWcvZw-1761294916617-0.0.1.1-604800000',
                        '__castle_fv__': 'shown',
                        '_ga': 'GA1.1.1686420863.1761294918',
                        'sticky-footer': 'no-animation',
                        '__cf_bm': '4DjAAZG5lIJWUoflchlGlDU_5R_IsbrUgk8RHe1PERw-1761296894-1.0.1.1-Zd6kgwldS44v4X_yLG6EW9yq56kea72F7Clz2bF3oCPPfGG72zzulhmkxuQGy4hsIPrw8bqPzipfX4rt.Uon6djbiXxrMjj3XOpQbt1TT4k',
                        'cf_clearance': 'rWyMCkePf0NVnRIJv6IoBsjhNYk2Okh2JhnLOMYGtPg-1761296896-1.2.1.1-lphddblsSa2A1I_xqnxmHA.qxKlM4TLcv3.nLY0ymlvaggjeJR9.o2o4MxhBvkda_RSQJICrCad_eJFeBPpLlfe8Og41RhpaGtsZYan33ZBopgQHCKMQDczX7K71yY0nkRCxv5Krlaj3RqeM2u4q_cyXL5nXlWMR2RJRqJZpVLOL1Lrs8lbmH03fI04doLxqtTLXFAv3Mlpn1OLBhWgNihKYEgykLScklcg89yDLIv4',
                        '__cf_bm': 'Yw9qDsZH4ZHTl4rqhr2.gZ69TLqAUFt9krX3bN7YxYA-1761296896.002394-1.0.1.1-8AgPkikM9OuQ8W99vd3HvCAA2xqc.dcdLbZMnm_YZsWfhtXrRgW2PYhnKRn4coRCob0wyDodNBe8QhmNNuOnSDQMduxXIPyH2hXfh7k6A_s0AtgmST8CV2I3HdSZnzo.',
                        '_ga_DBEM2FVVRF': 'GS2.1.s1761294917$o1$g1$t1761296896$j59$l0$h0',
                        '_ga_CSLL4ZEK4L': 'GS2.1.s1761294917$o1$g1$t1761296896$j59$l0$h0',
                    }

                    try:
                        target_url = urllib.parse.quote(link)
                        url = "http://api.scrape.do/?token={}&url={}".format(self.token, target_url)
                        response = await s.get(f'{url}', cookies=cookies, timeout=30)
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

                        submit_element = soup.select_one('div[class="wanted-person-submit"] p')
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
        async for data,s3_path,file_size,file_name in self.extract("s3://datalake/data/descriptive/fbi_gov/wanted/"):
            domain = urlparse(data.get('link')).netloc

            metadata = self.metadata.generate(
                link=data.get('link'),
                tags=[domain, 'deskriptif', 'lembaga international'],
                source=domain,
                title="FBI Most Wanted",
                category="Crime",
                sub_category='Ten Most Wanted Fugitives',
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
            # quit()