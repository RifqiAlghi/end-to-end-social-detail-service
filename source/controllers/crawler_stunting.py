import json
import hashlib
import os
import re
import traceback
import requests
import urllib.parse
import time

from s3 import S3
from slugify import slugify
from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
from controllers import Controllers
from helpers.metadata import Metadata
from rabbitmq.rabbitmq import RabbitMQ
from urllib.parse import urlparse

'''
command running:
python main.py crawler --mode=kemendagri --type=dashboard_stunting
python main.py --output=kemendagri_stunting_prov --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=table_stunting_seprov
python main.py --input=kemendagri_stunting_prov --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_stunting_provkabkota --destination=beanstalk crawler --mode=kemendagri --type=tabel_stunting_provkabkota 
python main.py --input=kemendagri_stunting_provkabkota --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_stunting_detail_anggaran --destination=beanstalk crawler --mode=kemendagri --type=dashboard_stunting_sub_giat
python main.py --input=kemendagri_stunting_detail_anggaran --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_stunting_sub_rincian --destination=beanstalk crawler --mode=kemendagri --type=dashboard_stunting_sro
python main.py --input=kemendagri_stunting_sub_rincian --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 crawler --mode=kemendagri --type=dashboard_stunting_ssro 

'''


class Stunting(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metadata = Metadata()
        self.link = f'{self.base_url}/keluarga-beresiko-stunting'
        self.rabbit = RabbitMQ()
        self.subtitle = 'Kementerian Kependudukan dan Pembangunan Keluarga'
        self.tahun = '2025'
        self.tahun_data = '2024'
        # self.path = f'download/bkkbn/{self.tahun_data}/nasional'
        self.path = f's3://datalake/data/statistics/kemendagri/sipd_hub/bkkbn/{self.tahun_data}/nasional'
        # self.path = 's3://datalake/data/statistics/kemendagri/sipd_hub/bkkbn/[tahun_data]/[provinsi]/[kabkot]'

    async def dashboard_beresiko_stunting(self):

        url = f"{self.base_url}/api/v2/dashboard_stunting"

        token = await self.token.get_token_from_mongo(email=self.email,password=self.password)
        res = await self.disphub_service.get_dashboard(
            token=token,
            tahun=self.tahun,
            tahun_data=self.tahun_data,
            url=url)

        if res.get('message') == 'Token expired':
            self.log.warning(f'Token expired')

            new_token = await self.token.get_login_session(
                email=self.email,
                password=self.password)

            status = await self.token.update_token(new_token=new_token,email=self.email)
            self.log.success(status.get('status'))

            res = await self.disphub_service.get_dashboard(
                token=new_token,
                tahun=self.tahun,
                tahun_data=self.tahun_data,
                url=url)

        data = res.get('data')
        data["tahun_data"] = self.tahun_data
        data["tahun_anggaran"] = self.tahun

        file_name = f"dashboard_stunting"
        s3_path = f'{self.path}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(data, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(link=f'{self.link}',
                                   s3_path=s3_path,
                                   file_size=file_size,
                                   file_name=file_name,
                                   subtitle=self.subtitle,
                                   range_data=f"{self.tahun_data}-{self.tahun}")


    async def tabel_seprovinsi(self):

        url = f'{self.base_url}/api/v2/tabel_stunting_seprovinsi'

        token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
        res = await self.disphub_service.get_table_seprov(
            token=token,
            tahun=self.tahun,
            tahun_data=self.tahun_data,
            url=url)

        if res.get('message') == 'Token expired':
            self.log.warning(f'Token expired')

            new_token = await self.token.get_login_session(
                email=self.email,
                password=self.password)

            status = await self.token.update_token(new_token=new_token,email=self.email)

            self.log.success(status.get('status'))

            res = await self.disphub_service.get_table_seprov(
                token=new_token,
                tahun=self.tahun,
                tahun_data=self.tahun_data,
                url=url)

        datas = res.get('data')
        file_name = f'table_stunting_nasional'
        s3_path = f'{self.path}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(datas, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(link=f'{self.link}',
                             s3_path=s3_path,
                             file_size=file_size,
                             file_name=file_name,
                             subtitle=self.subtitle,
                             range_data=f"{self.tahun_data}-{self.tahun}")

        self.log.success(f"success get meta_data {file_name}")

        for data in datas:
            prov_code = data['kode_prov']

            prov = re.sub(r'\W+', '_', data['nama_prov']).lower()

            job_prov_kab_kota = {
                "prov": prov,
                "kode_ddn": prov_code,
                "tahun": self.tahun,
                "tahun_data": self.tahun_data
            }
            self.output.put(json.dumps(job_prov_kab_kota))
            self.log.info(f'Success push {job_prov_kab_kota} to beanstalk')
            # quit()

    async def tabel_provkabkota(self):

        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/tabel_stunting_kabupaten'

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_table_kabkota(
                token=token,
                tahun=job.get('tahun'),
                tahun_data=job.get('tahun_data'),
                kode_ddn=job.get('kode_ddn'),
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)

                self.log.success(status.get('status'))

                res = await self.disphub_service.get_table_kabkota(
                    token=new_token,
                    tahun=job.get('tahun'),
                    tahun_data=job.get('tahun_data'),
                    kode_ddn=job.get('kode_ddn'),
                    url=url)

            datas = res.get('data')
            file_name = f'table_stunting_prov_{job.get("prov")}'
            s3_path = f'{self.path}/{job.get("prov")}/{file_name}.json'

            filtered = [item for item in datas if item.get("kode_ddn1", "").startswith(job.get('kode_ddn'))]

            # os.makedirs(f'{self.path}/{job.get("prov")}', exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), filtered)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=f'{self.link}',
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:
                kab_kota = re.sub(r'\W+', '_', data['nama_kabupaten']).lower()

                job_sub_giat = {
                    "prov": job.get('prov'),
                    "kab_kota": kab_kota,
                    "kode_ddn": data.get('kode_ddn1'),
                    "tahun": job.get('tahun'),
                    "tahun_data": job.get('tahun_data')
                }
                self.output.put(json.dumps(job_sub_giat))
                self.log.info(f'Success push {job_sub_giat} to beanstalk')
                # quit()

    async def dashboard_sub_giat(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-stunting'

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_sub_giat_stunting(
                token=token,
                tahun=job.get('tahun'),
                tahun_data=job.get('tahun_data'),
                kode_ddn=job.get('kode_ddn'),
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_sub_giat_stunting(
                    token=new_token,
                    tahun=job.get('tahun'),
                    tahun_data=job.get('tahun_data'),
                    kode_ddn=job.get('kode_ddn'),
                    url=url)

            datas = res.get('data').get('detail_stunting_subgiat')
            if not datas:
                continue

            sub_giat = f'detail_anggaran_stunting_{job.get("kab_kota")}'
            file_name = f'detail_anggaran_{job.get("kab_kota")}'
            s3_path = f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{sub_giat}/{file_name}.json'

            # os.makedirs(f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{sub_giat}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=f'{self.link}',
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:
                kode_sub_giat = data.get('kode_sub_giat')

                job_sro = {
                    "prov": job.get('prov'),
                    "kab_kota": job.get("kab_kota"),
                    "kode_ddn": data.get('kode_ddn'),
                    "kode_sub_giat": kode_sub_giat,
                    "sub_giat": sub_giat,
                    "tahun": job.get('tahun'),
                    "tahun_data": job.get('tahun_data')
                }
                self.output.put(json.dumps(job_sro))
                self.log.info(f'Success push {job_sro} to beanstalk')
                # quit()

    @Controllers.async_retry(delay=20)   # <-- ini dia dipakai sebagai decorator
    async def dashboard_sro(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            url = f'{self.base_url}/api/v2/detail-tabel-stunting'
            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_sro(
                token=token,
                tahun=job.get('tahun'),
                tahun_data=job.get('tahun_data'),
                kode_ddn=job.get('kode_ddn'),
                kode_sub_giat=job.get('kode_sub_giat'),
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_sro(
                    token=new_token,
                    tahun=job.get('tahun'),
                    tahun_data=job.get('tahun_data'),
                    kode_ddn=job.get('kode_ddn'),
                    kode_sub_giat=job.get('kode_sub_giat'),
                    url=url)

            datas = res.get('data').get('detail_stunting_subgiat_sro')
            kode_sub_giat = job.get('kode_sub_giat')
            file_name = re.sub(r'\W+', '', kode_sub_giat)
            s3_path = f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("sub_giat")}/{file_name}/{file_name}.json'

            # os.makedirs(
            #     f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("sub_giat")}/{file_name}',
            #     exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=f'{self.link}',
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:

                job_ssro = {
                    "prov": job.get('prov'),
                    "kab_kota": job.get("kab_kota"),
                    "kode_ddn": data.get('kode_ddn'),
                    "kode_sub_giat": kode_sub_giat,
                    "nama_sro":data.get('nama_sro'),
                    "kode_sro":data.get('kode_sro'),
                    "sub_giat": job.get('sub_giat'),
                    "tahun": job.get('tahun'),
                    "tahun_data": job.get('tahun_data')
                }
                self.output.put(json.dumps(job_ssro))
                self.log.info(f'Success push {job_ssro} to beanstalk')
                # quit()

    @Controllers.async_retry(delay=20)   # <-- ini dia dipakai sebagai decorator
    async def dashboard_ssro(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/stunting_ssro_provkabkota'
            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_ssro(
                token=token,
                tahun=job.get('tahun'),
                kode_sro=job.get('kode_sro'),
                kode_ddn=job.get('kode_ddn'),
                kode_sub_giat=job.get('kode_sub_giat'),
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_ssro(
                    token=new_token,
                    tahun=job.get('tahun'),
                    kode_sro=job.get('kode_sro'),
                    kode_ddn=job.get('kode_ddn'),
                    kode_sub_giat=job.get('kode_sub_giat'),
                    url=url)

            datas = {
                "nama_sro":job.get("nama_sro"),
                "kode_sro":job.get("kode_sro"),
                "data":res.get('data')
            }

            kode_sub_giat = re.sub(r'\W+', '', job.get('kode_sub_giat'))
            kode_sro = job.get('kode_sro')
            file_name = re.sub(r'\W+', '', kode_sro)
            s3_path = f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("sub_giat")}/{kode_sub_giat}/{file_name}/{file_name}.json'

            # os.makedirs(
            #     f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("sub_giat")}/{kode_sub_giat}/{file_name}',
            #     exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=f'{self.link}',
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")


    async def meta_data(self,link,s3_path,file_size,file_name,range_data,subtitle=None):
            domain = urlparse(link).netloc

            metadata = self.metadata.generate(
                link=link,
                tags=[domain, 'statistik', 'kementerian'],
                source=domain,
                title="Data Keluarga Miskin Ekstrem per Wilayah",
                sub_title=subtitle,
                category="Ekonomi",
                range_data=range_data,
                path_data=s3_path,
                path=[s3_path],
                region='Indonesia',
                level='Nasional',
                schedule_interval='yearly',
                crawl_method='Api',
                content_type=['json'],
                file_size=file_size
            )

            # os.makedirs(f"metadata/", exist_ok=True)
            # with open(f"metadata/{file_name}.json", "w", encoding="utf-8") as f:
            #     json.dump(metadata, f, indent=2, ensure_ascii=False)

            # file_size = os.path.getsize(s3_path)

            message = json.dumps(metadata)
            self.rabbit.send('portal.request', 'portal.request.se', message)
            self.log.success(f"success send metadata to rabbitmq {file_name}")