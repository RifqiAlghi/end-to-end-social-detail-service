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



class ICC(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.token = "5f18ba4efa0a4966b4cb76a5ca091a8b3a15249ec55"
        self.base_url = "https://www.icc-cpi.int"

    async def _get_link(self):
        async with AsyncSession(impersonate="chrome") as s:

            try:
                page = 0
                while True:
                    target_url = urllib.parse.quote(f'{self.base_url}/defendants?page={page}')
                    url = "http://api.scrape.do/?token={}&url={}".format(self.token, target_url)
                    response = await s.get(f'{url}', timeout=30)
                    response.raise_for_status()
                    soup = BeautifulSoup(response.text, 'html.parser')
                    get_link = [a.get('href') for a in soup.select('div[class="card-body"] div.col-9 a.btn.btn-light.rounded')]

                    if  not get_link:
                        break

                    for link in get_link:
                        if re.search('https://www\.icc-cpi\.int',link):
                            res_link = link
                        else:
                            res_link = f'{self.base_url}{link}'

                        # print(res_link)
                        yield res_link

                    page+=1

            except Exception as e:
                self.log.error(f"Error : {e}")
                # return {"error": str(e)}


    async def extract(self,path:str):
        try:
            async for link in self._get_link():

                if re.search(r'^https://www\.icc-cpi\.int/news/', link):
                    self.log.info(f'link berupa news, skipped {link}')
                    continue

                async with AsyncSession(impersonate="chrome") as s:
                    try:
                        print(link)
                        target_url = urllib.parse.quote(link)
                        url = "http://api.scrape.do/?token={}&url={}".format(self.token, target_url)
                        response = await s.get(f'{url}', timeout=30)
                        response.raise_for_status()
                        soup = BeautifulSoup(response.text, 'html.parser')

                        case_name = soup.select_one('h1[class="text-center display-4 page-title"] h3#caseTitle').text
                        desc = soup.select_one('div[id="casecontainer"] div[class="body_copy"] p').text
                        icc_case_number = soup.select_one('div[class="ICCCaseNumberStyling"] div[class*="field field--name-field-icc-case- field--type-string"]').get_text(strip=True)
                        icc_case_phase = soup.select_one('div[class="ICCCasePhase"] h2').get_text(strip=True)
                        defendant = [title.text for title in soup.select('div[class="aboutDefendant mod-9"] h4')]

                        about_defendant_element = soup.select('div[class="aboutDefendant mod-9"]')
                        about_defendant = [about.get_text(strip=True) for about in about_defendant_element] if about_defendant_element else []

                        image_elements = soup.select('div[class="imageContainer mod-3"] img')
                        image = [f"{self.base_url}{img.get('src')}" for img in image_elements] if image_elements else []

                        about_case_element = soup.select_one('li[class="lightGreyBack cell w75 cLeft whiteBorder aboutContent relative"]')
                        about_case = about_case_element.get_text(strip=True) if about_case_element else None

                        case_info_element = soup.select_one('li[id="caseDocuments"] a[title="Case information sheet"]')
                        case_information = case_info_element.get('href') if case_info_element else None

                        more_information = soup.select_one('div[class="col lightGreyBack ml-2"]')
                        if not more_information:
                            result = {}
                        else:
                            result = {}

                            bold_tags = more_information.select("p.bold, p.bold.pt-4")
                            for tag in bold_tags:
                                key = tag.get_text(strip=True)
                                next_p = tag.find_next_sibling("p")
                                if next_p:
                                    # jika di dalam <p> ada banyak <a>, ambil semua teks-nya
                                    links = [a.get_text(strip=True) for a in next_p.select("a")]
                                    # ambil juga teks biasa (di luar <a>)
                                    extra_text = next_p.get_text(" ", strip=True)
                                    if links:
                                        # gabungkan link + teks tambahan jika ada
                                        combined = []
                                        for a_tag in next_p.select("a"):
                                            text = a_tag.get_text(strip=True)
                                            # ambil teks setelah tag <a> (misal "(Presiding)")
                                            if a_tag.next_sibling and a_tag.next_sibling.string:
                                                text += " " + a_tag.next_sibling.string.strip()
                                            combined.append(text.strip())
                                        result[key] = combined
                                    else:
                                        result[key] = extra_text

                        timeline_data = []

                        timeline_container = soup.select_one("div.collapseTimeLine")
                        if timeline_container:
                            cards = timeline_container.select("div.card")
                            for card in cards:
                                header = card.select_one(".headerTimeline")
                                if not header:
                                    continue

                                date = header.select_one("h8")
                                title = header.select_one("p")

                                date_text = date.get_text(strip=True) if date else None
                                title_text = title.get_text(strip=True) if title else None

                                # Ambil isi body
                                body = card.select_one(".card-body")
                                if not body:
                                    continue

                                # Deskripsi utama (biasanya kolom kanan .col-8)
                                desc_col = body.select_one(".col-8")
                                description = None
                                case_number = None
                                links = []

                                if desc_col:
                                    ps = desc_col.select("p")
                                    for p in ps:
                                        # Ambil semua tautan dalam paragraf
                                        for a in p.select("a"):
                                            href = a.get("href")
                                            if href:
                                                links.append(f'{self.base_url}{href}')
                                        # Pisahkan case number (biasanya paragraf terakhir)
                                        if "ICC-" in p.get_text():
                                            case_number = p.get_text(strip=True)
                                        else:
                                            text = p.get_text(" ", strip=True)
                                            description = (description + " " + text).strip() if description else text

                                # Video info (jika ada kolom kiri .col-4)
                                video_col = body.select_one(".col-4")
                                video = None
                                if video_col:
                                    iframe = video_col.select_one("iframe")
                                    if iframe:
                                        src = iframe.get("src")
                                        caption = video_col.select_one("p.caption")
                                        source = video_col.select("p")[-1].get_text(strip=True) if video_col.select(
                                            "p") else None
                                        video = {
                                            "url": src,
                                            "caption": caption.get_text(strip=True) if caption else None,
                                            "source": source,
                                        }

                                timeline_data.append({
                                    "date": date_text,
                                    "title": title_text,
                                    "description": description,
                                    "video": video,
                                    "links": links,
                                    "case_number": case_number
                                })


                        data = {
                            'link':f'{link}',
                            'title':case_name,
                            'desc':desc,
                            'icc_case_number':icc_case_number,
                            'icc_case_phase':icc_case_phase,
                            'defendant': defendant,
                            'about_defendant':about_defendant,
                            'image':image,
                            'about_case':about_case,
                            'case_information':case_information,
                            'more_information':result,
                            'time_line':timeline_data
                        }

                        slug = slugify(data.get('title'))
                        hash_part = hashlib.md5(data.get('title').encode()).hexdigest()[:6]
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
        async for data,s3_path,file_size,file_name in self.extract("s3://datalake/data/descriptive/icc_cpi/"):
            domain = urlparse(data.get('link')).netloc

            metadata = self.metadata.generate(
                link=data.get('link'),
                tags=[domain, 'deskriptif', 'lembaga international'],
                source=domain,
                title="Trying individuals for genocide, war crimes, crimes against humanity, and aggression",
                category="Crime",
                description=data['desc'],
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
            # file_size = os.path.getsize(s3_path)

            message = json.dumps(metadata)
            self.rabbit.send('portal.request', 'portal.request.se', message)
            self.log.success(f"success send metadata to rabbitmq {file_name}")