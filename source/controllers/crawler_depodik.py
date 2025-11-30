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

'''
command running:

# nasional
python main.py crawler --mode=kemendagri --type=dashboard_depodik
python main.py crawler --mode=kemendagri --type=dashboard_dapodik_jumlah_anak_sekolah
python main.py crawler --mode=kemendagri --type=dashboard_dapodik_cross_analisis_ats_seprovinsi
python main.py --output=kemendagri_dapodik_nasional --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_dapodik_nasional
python main.py --input=kemendagri_dapodik_nasional --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_detail_dapodik_nasional --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_dapodik_nasional 
python main.py --input=kemendagri_detail_dapodik_nasional --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_sub_rincian_dapodik_nasional --destination=beanstalk crawler --mode=kemendagri --type=sub_rincian_objek_
python main.py --input=kemendagri_sub_rincian_dapodik_nasional --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --destination=beanstalk crawler --mode=kemendagri --type=sub_sub_rincian_objek_

# provinsi
python main.py --output=kemendagri_dapodik_provinsi --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_dapodik_provinsi
python main.py --input=kemendagri_dapodik_provinsi --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_detail_dapodik_provinsi --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_dapodik_provinsi 
python main.py --input=kemendagri_detail_dapodik_provinsi --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_sub_rincian_dapodik_provinsi --destination=beanstalk crawler --mode=kemendagri --type=sub_rincian_objek_provinsi
python main.py --input=kemendagri_sub_rincian_dapodik_provinsi --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --destination=beanstalk crawler --mode=kemendagri --type=sub_sub_rincian_objek_provinsi

# kabupaten
python main.py --output=kemendagri_dapodik_kabupaten --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_dapodik_kabupaten
python main.py --input=kemendagri_dapodik_kabupaten --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_detail_dapodik_kabupaten --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_dapodik_kabupaten
python main.py --input=kemendagri_detail_dapodik_kabupaten --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_sub_rincian_dapodik_kabupaten --destination=beanstalk crawler --mode=kemendagri --type=sub_rincian_objek_kabupaten
python main.py --input=kemendagri_sub_rincian_dapodik_kabupaten --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --destination=beanstalk crawler --mode=kemendagri --type=sub_sub_rincian_objek_kabupaten

'''

class Depodik(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.link = f'{self.base_url}/dapodik'
        self.subtitle = 'Kementerian Pendidikan Dasar dan Menengah'
        self.tahun = '2025'
        self.tahun_data = '2024'
        # self.path = f'download/kemendikdasmen/{self.tahun_data}'
        self.path = f's3://datalake/data/statistics/kemendagri/sipd_hub/kemendikdasmen/{self.tahun_data}'
        # self.path = 's3://datalake/data/statistics/kemendagri/sipd_hub/kemendikdasmen/[tahun_data]/[kategori]/[provinsi]/[kabkot]'


    '''GET DASHBOARD'''

    async def dashboard_dapodik(self):

        url = f"{self.base_url}/api/v2/dashboard_dapodik"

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

        file_name = f"dashboard_depodik"
        s3_path = f'{self.path}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(data, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(
            link=self.link,
            s3_path=s3_path,
            file_size=file_size,
            file_name=file_name,
            subtitle=self.subtitle,
            range_data=f"{self.tahun_data}-{self.tahun}")

    async def dashboard_dapodik_jumlah_anak_sekolah(self):

        url = f"{self.base_url}/api/v2/dashboard_dapodik_jumlah_anak_sekolah"
        json_data = {
                'kode_prov': '00',
                'tahun_data': '2024',
            }
        token = await self.token.get_token_from_mongo(email=self.email,password=self.password)
        res = await self.disphub_service.get_json_optional(
            token=token,
            json_data=json_data,
            url=url)

        if res.get('message') == 'Token expired':
            self.log.warning(f'Token expired')

            new_token = await self.token.get_login_session(
                email=self.email,
                password=self.password)

            status = await self.token.update_token(new_token=new_token,email=self.email)
            self.log.success(status.get('status'))

            res = await self.disphub_service.get_json_optional(
                token=new_token,
                json_data=json_data,
                url=url)

        datas = {
            "tahun_data": self.tahun_data,
            "tahun_anggaran": self.tahun,
            "data": res.get('data')
        }

        file_name = f"dashboard_dapodik_jumlah_anak_sekolah"
        s3_path = f'{self.path}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(datas, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(
            link=self.link,
            s3_path=s3_path,
            file_size=file_size,
            file_name=file_name,
            subtitle=self.subtitle,
            range_data=f"{self.tahun_data}-{self.tahun}")


    async def dashboard_dapodik_cross_analisis_ats_seprovinsi(self):

        url = f'{self.base_url}/api/v2/dashboard_dapodik_cross_analisis_ats_seprovinsi'

        token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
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

        datas = res.get('data')
        file_name = f'dashboard_dapodik_cross_analisis_ats_seprovinsi'
        s3_path = f'{self.path}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(datas, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(link=self.link,
                             s3_path=s3_path,
                             file_size=file_size,
                             file_name=file_name,
                             subtitle=self.subtitle,
                             range_data=f"{self.tahun_data}-{self.tahun}")



    '''GET TABLE'''

    async def tabel_dapodik_nasional(self):

        url = f'{self.base_url}/api/v2/tabel_dapodik_seprovinsi'

        json_data = {
            'nama_prov': '',
            'tahun': self.tahun,
            'tahun_data': self.tahun_data,
        }

        token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
        res = await self.disphub_service.get_json_optional(
            token=token,
            json_data=json_data,
            url=url)

        if res.get('message') == 'Token expired':
            self.log.warning(f'Token expired')

            new_token = await self.token.get_login_session(
                email=self.email,
                password=self.password)

            status = await self.token.update_token(new_token=new_token,email=self.email)

            self.log.success(status.get('status'))

            res = await self.disphub_service.get_json_optional(
                token=new_token,
                json_data=json_data,
                url=url)

        datas = res.get('data')
        file_name = f'tabel_dapodik_nasional'
        path_data = f'{self.path}/nasional'
        s3_path = f'{path_data}/{file_name}.json'

        # os.makedirs(f"{self.path}/nasional", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(datas, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(link=self.link,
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
                "kode_prov": prov_code,
                "tahun": self.tahun,
                "tahun_data": self.tahun_data,
                'path_data':f'{path_data}'
            }
            self.output.put(json.dumps(job_prov_kab_kota))
            self.log.info(f'Success push {job_prov_kab_kota} to beanstalk')
            # quit()


    async def tabel_dapodik_provinsi(self):

        url = f'{self.base_url}/api/v2/tabel_dapodik_provinsi'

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
        file_name = f'tabel_dapodik_provinsi'
        path_data = f'{self.path}/provinsi'
        s3_path = f'{path_data}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(datas, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(link=self.link,
                             s3_path=s3_path,
                             file_size=file_size,
                             file_name=file_name,
                             subtitle=self.subtitle,
                             range_data=f"{self.tahun_data}-{self.tahun}")

        self.log.success(f"success get meta_data {file_name}")

        for data in datas:
            kode_ddn = data['kode_ddn']

            prov = re.sub(r'\W+', '_', data['nama_prov']).lower()

            job_prov_kab_kota = {
                "prov": prov,
                "kode_ddn": kode_ddn,
                "tahun": self.tahun,
                "tahun_data": self.tahun_data,
                "path_data": f'{path_data}'
            }
            self.output.put(json.dumps(job_prov_kab_kota))
            self.log.info(f'Success push {job_prov_kab_kota} to beanstalk')
            # quit()


    async def tabel_dapodik_kabupaten(self):

        url = f'{self.base_url}/api/v2/tabel_dapodik_kabupaten'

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
        file_name = f'tabel_dapodik_kabupaten'
        path_data = f'{self.path}/kabupaten'
        s3_path = f'{path_data}/{file_name}.json'

        # os.makedirs(f"{self.path}", exist_ok=True)
        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
        #     json.dump(datas, f, indent=2, ensure_ascii=False)
        # self.log.success(f"success get data {file_name}")
        # file_size = os.path.getsize(s3_path)

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(link=self.link,
                             s3_path=s3_path,
                             file_size=file_size,
                             file_name=file_name,
                             subtitle=self.subtitle,
                             range_data=f"{self.tahun_data}-{self.tahun}")

        self.log.success(f"success get meta_data {file_name}")

        for data in datas:
            kode_ddn = data['kode_kabkota']

            kabkota = re.sub(r'\W+', '_', data['nama_kabkota']).lower()

            job_prov_kab_kota = {
                "kabkota": kabkota,
                "kode_ddn": kode_ddn,
                "tahun": self.tahun,
                "tahun_data": self.tahun_data,
                "path_data": f'{path_data}'
            }
            self.output.put(json.dumps(job_prov_kab_kota))
            self.log.info(f'Success push {job_prov_kab_kota} to beanstalk')
            # quit()



    '''GET DETAIL TABLE'''

    async def detail_tabel_dapodik_nasional(self):

        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-dapodik'

            json_data = {
                'kode_prov': job.get('kode_prov'),
                'kode_ddn': '',
                'kode_sub_giat': '',
                'tahun': job.get('tahun'),
                'tahun_data': job.get('tahun_data'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)

                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = res.get('data').get('detail_tabel_dapodik_seprovinsi')
            if not datas:
                continue

            file_name = f'detail_anggaran_pendidikan_seprovinsi_{job.get("prov")}'
            path_data = f'{job.get("path_data")}/{job.get("prov")}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}', exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:

                job_sub_giat = {
                    "prov": job.get('prov'),
                    "kode_prov":job.get('kode_prov'),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "tahun_data": job.get('tahun_data'),
                    "path_data":path_data
                }
                self.output.put(json.dumps(job_sub_giat))
                self.log.info(f'Success push {job_sub_giat} to beanstalk')
                # quit()


    async def detail_tabel_dapodik_provinsi(self):

        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-dapodik'

            json_data = {
                'kode_prov': '',
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': '',
                'tahun': job.get('tahun'),
                'tahun_data': job.get('tahun_data'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)

                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = res.get('data').get('detail_tabel_dapodik_byprovinsi')
            if not datas:
                continue

            file_name = f'detail_anggaran_pendidikan_provinsi_{job.get("prov")}'
            path_data = f'{job.get("path_data")}/{job.get("prov")}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}', exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:

                job_sub_giat = {
                    "prov": job.get('prov'),
                    "kode_ddn":data.get('kode_ddn'),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "tahun_data": job.get('tahun_data'),
                    "path_data":path_data
                }
                self.output.put(json.dumps(job_sub_giat))
                self.log.info(f'Success push {job_sub_giat} to beanstalk')


    async def detail_tabel_dapodik_kabupaten(self):

        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-dapodik'

            json_data = {
                'kode_prov': '',
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': '',
                'tahun': job.get('tahun'),
                'tahun_data': job.get('tahun_data'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)

                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = res.get('data').get('detail_tabel_dapodik_bykabupaten')
            if not datas:
                continue

            file_name = f'detail_anggaran_pendidikan_daerah_{job.get("prov")}'
            path_data = f'{job.get("path_data")}/{job.get("kabkota")}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}', exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:

                job_sub_giat = {
                    "kabkota": job.get('kabkota'),
                    "kode_ddn":data.get('kode_ddn'),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "tahun_data": job.get('tahun_data'),
                    "path_data":path_data
                }
                self.output.put(json.dumps(job_sub_giat))
                self.log.info(f'Success push {job_sub_giat} to beanstalk')


    '''GET SUB RINCIAN'''

    async def sub_rincian_objek_(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-dapodik'

            json_data = {
                'kode_prov': job.get('kode_prov'),
                'kode_ddn': '',
                'kode_sub_giat': job.get('kode_sub_giat'),
                'tahun': job.get('tahun'),
                'tahun_data': job.get('tahun_data'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = res.get('data').get('detail_tabel_dapodik_seprovinsi_sro')
            if not datas:
                continue

            file_name = f'sub_rincian_objek_penyediaan_gaji_dan_tunjangan_asn'
            path = re.sub(r"\W+", "", job.get("kode_sub_giat"))
            path_data = f'{job.get("path_data")}/{path}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:
                job_sro = {
                    "kode_ddn": data.get('kode_prov'),
                    "kode_sro":data.get('kode_sro'),
                    "nama_sro":data.get("nama_sro"),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "path_data": path_data
                }
                self.output.put(json.dumps(job_sro))
                self.log.info(f'Success push {job_sro} to beanstalk')
                # quit()

    async def sub_rincian_objek_provinsi(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-dapodik'

            json_data = {
                'kode_prov': '',
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': job.get('kode_sub_giat'),
                'tahun': job.get('tahun'),
                'tahun_data': job.get('tahun_data'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = res.get('data').get('detail_tabel_dapodik_provinsi_sro')
            if not datas:
                continue

            file_name = f'sub_rincian_objek_penyediaan_gaji_dan_tunjangan_asn'
            path = re.sub(r"\W+", "", job.get("kode_sub_giat"))
            path_data = f'{job.get("path_data")}/{path}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:
                job_sro = {
                    "kode_ddn": data.get('kode_prov'),
                    "kode_sro":data.get('kode_sro'),
                    "nama_sro":data.get("nama_sro"),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "path_data": path_data
                }
                self.output.put(json.dumps(job_sro))
                self.log.info(f'Success push {job_sro} to beanstalk')


    async def sub_rincian_objek_kabupaten(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job

            url = f'{self.base_url}/api/v2/detail-tabel-dapodik'

            json_data = {
                'kode_prov': '',
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': job.get('kode_sub_giat'),
                'tahun': job.get('tahun'),
                'tahun_data': job.get('tahun_data'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = res.get('data').get('detail_tabel_dapodik_provinsi_sro')
            if not datas:
                continue

            file_name = f'sub_rincian_objek_penyediaan_gaji_dan_tunjangan_asn'
            path = re.sub(r"\W+", "", job.get("kode_sub_giat"))
            path_data = f'{job.get("path_data")}/{path}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

            for data in datas:
                job_sro = {
                    "kode_ddn": data.get('kode_prov'),
                    "kode_sro":data.get('kode_sro'),
                    "nama_sro":data.get("nama_sro"),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "path_data": path_data
                }
                self.output.put(json.dumps(job_sro))
                self.log.info(f'Success push {job_sro} to beanstalk')


    '''GET SUB SUB RINCIAN OBJEK'''

    async def sub_sub_rincian_objek_(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            url = f'{self.base_url}/api/v2/dapodik_ssro_seprov'

            json_data = {
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': job.get('kode_sub_giat'),
                'kode_sro': job.get('kode_sro'),
                'tahun': job.get('tahun'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = {
                'kode_sro':job.get('kode_sro'),
                'nama_sro':job.get('nama_sro'),
                'data':res.get('data')
            }

            if not datas:
                continue

            file_name = 'sub_sub_rincian_objek_belanja_gaji_pokok_pns'
            path = re.sub(r"\W+", "", job.get("kode_sro"))
            path_data = f'{job.get("path_data")}/{path}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")

    async def sub_sub_rincian_objek_provinsi(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            url = f'{self.base_url}/api/v2/dapodik_ssro_provkabkota'

            json_data = {
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': job.get('kode_sub_giat'),
                'kode_sro': job.get('kode_sro'),
                'tahun': job.get('tahun'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = {
                'kode_sro':job.get('kode_sro'),
                'nama_sro':job.get('nama_sro'),
                'data':res.get('data')
            }

            if not datas:
                continue

            file_name = 'sub_sub_rincian_objek_belanja_gaji_pokok_pns'
            path = re.sub(r"\W+", "", job.get("kode_sro"))
            path_data = f'{job.get("path_data")}/{path}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}")
            self.log.success(f"success get meta_data {file_name}")


    async def sub_sub_rincian_objek_kabupaten(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            url = f'{self.base_url}/api/v2/dapodik_ssro_provkabkota'

            json_data = {
                'kode_ddn': job.get('kode_ddn'),
                'kode_sub_giat': job.get('kode_sub_giat'),
                'kode_sro': job.get('kode_sro'),
                'tahun': job.get('tahun'),
            }

            token = await self.token.get_token_from_mongo(email=self.email, password=self.password)
            res = await self.disphub_service.get_json_optional(
                token=token,
                json_data=json_data,
                url=url)

            if res.get('message') == 'Token expired':
                self.log.warning(f'Token expired')

                new_token = await self.token.get_login_session(
                    email=self.email,
                    password=self.password)

                status = await self.token.update_token(new_token=new_token, email=self.email)
                self.log.success(status.get('status'))

                res = await self.disphub_service.get_json_optional(
                    token=new_token,
                    json_data=json_data,
                    url=url)

            datas = {
                'kode_sro':job.get('kode_sro'),
                'nama_sro':job.get('nama_sro'),
                'data':res.get('data')
            }

            if not datas:
                continue

            file_name = 'sub_sub_rincian_objek_belanja_gaji_pokok_pns'
            path = re.sub(r"\W+", "", job.get("kode_sro"))
            path_data = f'{job.get("path_data")}/{path}'
            s3_path = f'{path_data}/{file_name}.json'

            # os.makedirs(f'{path_data}',exist_ok=True)
            # with open(f"{s3_path}", "w", encoding="utf-8") as f:
            #     json.dump(datas, f, indent=2, ensure_ascii=False)
            # self.log.success(f"success get data {file_name}")
            # file_size = os.path.getsize(s3_path)

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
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
                title="Data Pokok Pendidikan (Dapodik)",
                sub_title=subtitle,
                category="Pendidikan",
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