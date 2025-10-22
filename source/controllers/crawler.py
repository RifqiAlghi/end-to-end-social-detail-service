import json
import requests

from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
from controllers import Controllers
from helpers.metadata import Metadata
from rabbitmq.rabbitmq import RabbitMQ
from urllib.parse import urlparse
from datetime import datetime



class BloombergMarketData(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = 'https://www.bloomberg.com/quote/USDIDR%3ACUR'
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

    async def fetch_api(self):
        async with AsyncSession(impersonate="chrome") as s:

            cookies = {
                '__sppvid': '792c4916-1739-44a2-8fc3-da89c7a7b39f',
                'exp_pref': 'APAC',
                'session_id': '019a0196-406c-7f21-952b-f49e3b294b45',
                '_session_id_backup': '019a0196-406c-7f21-952b-f49e3b294b45',
                'agent_id': '019a0196-406c-7a38-aae8-e44285783a65',
                'session_key': '02b8e69b130c70ff51b895cc1c7910eb1e930b5e',
                'bbgconsentstring': 'req1fun1pad1',
                'consentUUID': '54d60116-68c3-4ea1-a5c0-f4404b6b6302',
                'usnatUUID': 'd8b260e2-b941-4102-b562-a42414e5f8c9',
                'geo_info': '{%22country%22:%22ID%22%2C%22region%22:%22Asia%22%2C%22fieldN%22:%22hf%22}|1761568018664',
                'bdfpc': '004.9631554177.1760963218793',
                'gatehouse_id': '019a0196-4e86-70ae-9f0b-55fb6ad9c252',
                'geo_info': '%7B%22countryCode%22%3A%22ID%22%2C%22country%22%3A%22ID%22%2C%22field_n%22%3A%22hf%22%2C%22trackingRegion%22%3A%22Asia%22%2C%22cacheExpiredTime%22%3A1761568019439%2C%22region%22%3A%22Asia%22%2C%22fieldN%22%3A%22hf%22%7D%7C1761568019439',
                '_gcl_au': '1.1.1438946366.1760963219',
                '_fbp': 'fb.1.1760963219776.648184468332705119',
                'pxcts': '13a995c6-adb0-11f0-bc52-2fd1bbc53852',
                '_pxvid': '10ba502a-adb0-11f0-b23b-7f5b7e098c64',
                '_scor_uid': '2682130321c34737ba4ca501e5016efb',
                '__spdt': 'f05f2f7daa584e05b92469f9a33920da',
                '_reg-csrf': 's%3AlR6S7L1KEgQCtAfQgiKTg8PE.EKvG%2FVVsSTGDYAST72%2BaSvAIXp%2Bd1hh6x387ftEbVSM',
                '_tt_enable_cookie': '1',
                '_ttp': '01K80SCMM5P0YETK50ZX0EY0X6_.tt.1',
                'AMP_MKTG_4c214fdb8b': 'JTdCJTIycmVmZXJyZXIlMjIlM0ElMjJodHRwcyUzQSUyRiUyRnd3dy5nb29nbGUuY29tJTJGJTIyJTJDJTIycmVmZXJyaW5nX2RvbWFpbiUyMiUzQSUyMnd3dy5nb29nbGUuY29tJTIyJTdE',
                'afUserId': '119e69e7-8224-4e4c-8c20-b7a22104bfa6-p',
                'AF_SYNC': '1760963220471',
                '_ga': 'GA1.1.985787036.1760963221',
                '_cc_id': 'bc0c3c2a3785cfd98e085f8a1c1778e4',
                'panoramaId': '591dc7fedfa0fd9121a211a71ca416d53938d74ca419e3775c9f9dcac7ced370',
                'panoramaIdType': 'panoIndiv',
                '_scid': '4hyj3RzsaQs1OGgZjMz2PeMhb18uIpUu',
                '_sctr': '1%7C1760979600000',
                '__stripe_mid': 'ddd1f372-d53b-407c-8d8d-27dfb92fc6d4ed2d1c',
                '__stripe_sid': '830f77e8-2058-484c-8493-95da72b06c250b94e0',
                '_user-data': '%7B%22status%22%3A%22anonymous%22%7D',
                'optimizelyEndUserId': 'oeu1761021080899r0.1807469767973373',
                '_parsely_session': '{%22sid%22:3%2C%22surl%22:%22https://www.bloomberg.com/subscriptions/checkout?id=AB5DC5&in_source=quote-wall%22%2C%22sref%22:%22%22%2C%22sts%22:1761021081111%2C%22slts%22:1761009090460}',
                '_parsely_visitor': '{%22id%22:%22pid=d46f0fea-4ab0-41ec-a488-dc28152e38ef%22%2C%22session_count%22:3%2C%22last_session_ts%22:1761021081111}',
                '__gads': 'ID=0886342569a02ef1:T=1761021382:RT=1761021382:S=ALNI_Mai_ljQcew17rpgzkzewUDE18Sfmg',
                'com.bloomberg.player.volume.level': '1',
                '__sppvid': '9ac95caa-7020-4fba-94f5-d5e8364107b9',
                '_px3': 'bf182fddb10211f7edd37ff0548a90c303e004fa742e350d6735a97c0741bc57:70ueIz6y3zrbKEzB9gXdZu5hl5nkUebCof55KkaCrR0uuidgtDdRfgHAx/4iPS3zRuN0r5PsMPZy7RZCJIuajw==:1000:xZdzRGhx8WUxswMR2MkFuW2g2wAryfTWKnM5FsvljExW+Bs1YOuUQ9GnEeNoSlNAwmKh292enANOoON5qyzU6PX7GkxUHEkH3Oy8qIcxROIA4Zfmc1E4k1HkxyehW9lboXoD54VwJ5/SzyXpmd6h1rBnCSSKQGJq0HO4VBCahTqGDvoqy/4CTQi6VW2GK1JrUuobqyDQpuBFdnrKwlurhKKXTZ9tXvI6ywHD66AjG58=',
                'g_state': '{"i_l":0,"i_ll":1761021952831,"i_b":"EuJqRwgwmLZhiCHiBOVB6GkyP+H8K9JrxnGoOZF3uSw"}',
                '_last-refresh': '2025-10-21%204%3A48',
                'country_code': 'SG',
                '_rdt_uuid': '1760963219667.dcddac64-8f19-4617-a1b4-fdc8801b3eb8',
                '_uetsid': '13617dc0adb011f0a628215c1ae87489',
                '_uetvid': '13619300adb011f0beed8b615d4b14b3',
                '_px2': 'eyJ1IjoiMzliMzBkOTAtYWUzOS0xMWYwLTkyY2ItY2ZlZmQwYWI4ZWI2IiwidiI6IjEwYmE1MDJhLWFkYjAtMTFmMC1iMjNiLTdmNWI3ZTA5OGM2NCIsInQiOjE3NjEwMjI0MjYyNjksImgiOiI5MGUxMjZhZjdjMjhmYzQ2NmJjYTYzNTQzNTAwMTIwYjU2NGIyZDJkMWM5ZmY3ZGExNTQxOWZiODdhMTQ4ZDFiIn0=',
                'panoramaId_expiry': '1761626927195',
                'ttcsid_CSN3O6BC77UF5CI6702G': '1761021058573::-Fux3OTzVb3aDwvkUtCn.2.1761022127859.0',
                'ttcsid': '1761021058574::3FLya6RtTseq7iQvMpgJ.2.1761022127859.0',
                'AMP_4c214fdb8b': 'JTdCJTIyZGV2aWNlSWQlMjIlM0ElMjJlMzkyYTljNy1lMDM1LTRkMDMtYWQ0Ny0xNTBhNmQwMmI5MTElMjIlMkMlMjJzZXNzaW9uSWQlMjIlM0ExNzYxMDIxMDU4NzI4JTJDJTIyb3B0T3V0JTIyJTNBZmFsc2UlMkMlMjJsYXN0RXZlbnRUaW1lJTIyJTNBMTc2MTAyMjEyNzk0MCUyQyUyMmxhc3RFdmVudElkJTIyJTNBMTM3JTJDJTIycGFnZUNvdW50ZXIlMjIlM0EyNSU3RA==',
                '_scid_r': '-Jyj3RzsaQs1OGgZjMz2PeMhb18uIpUuR7QDeQ',
                '_ga_GQ1PBLXZCT': 'GS2.1.s1761021058$o3$g1$t1761022128$j22$l0$h0',
                '_reg-csrf-token': 'zsDtXHux-4D-K2h2u3qyQrfzG1ot4Gqxr_H4',
                '_pxde': '4b1d8c5552e7a8854f469546db09b4cbaaa62ce41e3b02adf9a522504d1921d9:eyJ0aW1lc3RhbXAiOjE3NjEwMjIyMDA2ODAsImZfa2IiOjAsImlwY19pZCI6W119',
                '_pxhd': 'NvHmv3CyNXqWyiAHOrgT0PhOdEqmLbjRv6e8xZKihoppUzFWRTPVpuPyz0x/Q4S-aHtmjY/OB5PFI3INjZYmAw==:ClMzcZtW43H62rO61xN70hVHyIMzPz9lo--YC-ebauFPBH1vdYpHkXkgTBEQx6flQ7rrehhb77904kRWZL7wTm0mTuwQdXBQZsuKTyapOq8=',
            }

            try:
                response = await s.get(self.base_url, cookies=cookies, timeout=30)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')
                get_script = soup.select_one('script[id="__NEXT_DATA__"]')
                script_get_index = get_script.contents.pop()
                script = json.loads(str(script_get_index))
                return script.get('props').get('pageProps').get('quote')

            except Exception as e:
                self.log.error(f"Error : {e}")
                return {"error": str(e)}


    async def main(self):
        try:
            alert = f'== Log Report Bloomberg market Data ==\n\n'
            data = await self.fetch_api()

            self.output.put(str.encode(json.dumps(data)))
            self.log.success(f'success send metadata to kafka topic sc_bloomberg_market_data_daily')
            alert += f'✅ Success send metadata to kafka topic sc_bloomberg_market_data_daily\n'

            # domain = urlparse(self.base_url).netloc

            # metadata = self.metadata.generate(
            #     link=self.base_url,
            #     tags=[domain, 'statistik', 'lembaga international'],
            #     source=domain,
            #     title="USD-IDR X-RATE Indonesia",
            #     category="Ekonomi",
            #     path_data='sc_bloomberg_market_data_daily',
            #     path=['sc_bloomberg_market_data_daily'],
            #     region='Internasional',
            #     level='Negara',
            #     schedule_interval='daily',
            #     crawl_method='Html Scraping',
            #     content_type=['json']
            # )

            # message = json.dumps(metadata)
            # self.rabbit.send('portal.request', 'portal.request.se', message)
            # self.log.success(f"success send metadata to rabbitmq")
            # alert += f'✅ success send metadata to rabbitmq\n'
            alert += f'🕒 {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'

            self.send_telegram_alert(alert)

            # S3.upload_json(s3_path_meta.replace("s3://datalake/", ""), metadata)
            # self.log.success(f"success upload to s3 {s3_path_meta}")

            # with open(f"download/bloomberg_data.json", "w", encoding="utf-8") as f:
            #     json.dump(data, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data bloomberg_data")

            # with open(f"metadata/bloomberg_metadata.json", "w", encoding="utf-8") as f:
            #     json.dump(metadata, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get metadata bloomberg_metadata")

            # print(json.dumps(metadata,indent=3))

        except KeyboardInterrupt:
            print("Process interrupted")
        except Exception as e:
            print(f"Unexpected error: {e}")