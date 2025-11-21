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
python main.py crawler --mode=kemendagri --type=dashboard_uhc
python main.py --output=kemendagri_bpjs_prov --destination=beanstalk --beanstalk-host=192.168.20.175 --beanstalk-port=11300  crawler --mode=kemendagri --type=table_bpjs_seprov
python main.py --input=kemendagri_bpjs_prov --source=beanstalk --beanstalk-host=192.168.20.175 --beanstalk-port=11300 --output=kemendagri_bpjs_provkabkota --destination=beanstalk crawler --mode=kemendagri --type=tabel_bpjs_provkabkota 
python main.py --input=kemendagri_bpjs_provkabkota --source=beanstalk --beanstalk-host=192.168.20.175 --beanstalk-port=11300 --output=kemendagri_bpjs_detail_anggaran --destination=beanstalk crawler --mode=kemendagri --type=dashboard_uhc_sub_giat
python main.py --input=kemendagri_bpjs_detail_anggaran --source=beanstalk --beanstalk-host=192.168.20.175 --beanstalk-port=11300 crawler --mode=kemendagri --type=dashboard_uhc_sro 
'''

class BpjsKesehatan(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.base_url = "https://sipdhub.kemendagri.go.id"
        self.email = 'admin@example.com'
        self.password = 'boO#AqJf4NGFxhdQ0hME'
        self.tahun = '2026'
        self.tahun_data = '2025'
        # self.path = f'download/{self.tahun_data}/nasional'
        self.path = f's3://datalake/data/statistics/kemendagri/sipd_hub/bpjs_kesehatan/{self.tahun_data}/nasional'
        # self.path = 's3://datalake/data/statistics/kemendagri/sipd_hub/bpjs_kesehatan/[tahun]/[provinsi]/[kabkot]'

    async def login_session(self):
        async with AsyncSession(impersonate="chrome") as s:
            try:
                # url = f"{self.base_url}/api/login"
                # response = await s.post(f'{url}',
                #                        data={
                #                            'email': self.email,
                #                            'password': self.password,
                #                        },
                #                        timeout=30)
                # response.raise_for_status()
                # res = response.json()
                # print(res.get('data').get('token'))
                # return res.get('data').get('token')
                return "eyJkZXRhaWxVc2VyIjp7InVzZXJJZCI6MjQsInV1aWQiOiJjOWI1NWFjMy1kZTc2LTQ1ZmMtYmUyMy03NDczMDFlZWI1OTYiLCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwiY2xpZW50SWQiOiJ1czNKKk0wTSpAIiwiaWRSb2xlIjoxLCJpZERhZXJhaCI6MX0sImV4cGlyYXRpb25UaW1lIjoiMjAyNS0xMS0xNCAxMDozNCJ9.dee888291df3fc58099381924d7a1c19d23016d2e32f6d260764f9af11cd35df"

            except Exception as e:
                self.log.error(f"Error : {e}")
                # return {"error": str(e)}

    async def dashboard_uhc(self):
        async with AsyncSession(impersonate="chrome") as s:
            try:
                headers = {
                    'x-sipdhub': await self.login_session(),
                }

                json_data = {
                    'kode_ddn': '',
                    'kode_prov': '',
                    'tahun': self.tahun,
                    'tahun_data': self.tahun_data,
                }
                url = f"{self.base_url}/api/v2/dashboard_uhc"
                response = await s.post(f'{url}',
                                       headers=headers,
                                       json=json_data,
                                       timeout=30)
                response.raise_for_status()
                data = response.json().get('data')
                data["tahun_data"] = self.tahun_data
                data["tahun_anggaran"] = self.tahun

                file_name = f"dashboard_universal_health_coverage"
                s3_path = f'{self.path}/{file_name}.json'

                # os.makedirs(f"{self.path}", exist_ok=True)
                # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                #     json.dump(data, f, indent=2, ensure_ascii=False)
                # self.log.success(f"success get data {file_name}")
                # file_size = os.path.getsize(s3_path)

                S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
                self.log.success(f"success upload data to s3 {self.path}")
                file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                await self.meta_data(link=f'{self.base_url}/bpjs-kesehatan',
                                           s3_path=s3_path,
                                           file_size=file_size,
                                           file_name=file_name,
                                           subtitle="dashboard_universal_health_coverage",
                                           range_data=self.tahun)


                # return data

            except Exception as e:
                traceback.print_exc()
                self.log.error(f"Error : {e}")
                # return {"error": str(e)}

    async def table_bpjs_seprov(self):
        async with AsyncSession(impersonate="chrome") as s:
            try:
                headers = {
                    'x-sipdhub': await self.login_session(),
                }

                json_data = {
                    'tahun': self.tahun,
                    'tahun_data': self.tahun_data,
                }
                url = f"{self.base_url}/api/v2/tabel_bpjs_seprov"
                response = await s.post(f'{url}',
                                       headers=headers,
                                       json=json_data,
                                       timeout=30)
                response.raise_for_status()
                datas = response.json().get('data')

                file_name = f'table_bpjs_nasional'
                s3_path = f'{self.path}/{file_name}.json'

                # os.makedirs(f"{self.path}", exist_ok=True)
                # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                #     json.dump(datas, f, indent=2, ensure_ascii=False)
                # self.log.success(f"success get data {file_name}")
                # file_size = os.path.getsize(s3_path)

                S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
                self.log.success(f"success upload data to s3 {self.path}")
                file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                await self.meta_data(link=f'{self.base_url}/bpjs-kesehatan',
                                     s3_path=s3_path,
                                     file_size=file_size,
                                     file_name=file_name,
                                     subtitle=f"tabel_bpjs_nasional",
                                     range_data=self.tahun)
                self.log.success(f"success get meta_data {file_name}")

                for data in datas:

                    prov_code = data['kode']

                    prov = re.sub('\W+','_',data['nama']).lower()


                    job_prov_kab_kota = {
                        "prov":prov,
                        "kode_ddn":prov_code,
                        "tahun":self.tahun,
                        "tahun_data":self.tahun_data
                    }
                    self.output.put(json.dumps(job_prov_kab_kota))
                    self.log.info(f'Success push {job_prov_kab_kota} to beanstalk')
                    # quit()
            except Exception as e:
                traceback.print_exc()
                self.log.error(f"Error : {e}")

    async def tabel_bpjs_provkabkota(self):

        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            try:
                async with AsyncSession(impersonate="chrome") as s:
                    try:
                        headers = {
                            'x-sipdhub': await self.login_session(),
                        }

                        json_data = {
                            'kode_ddn': job.get('kode_ddn'),
                            'tahun': job.get('tahun'),
                            'tahun_data': job.get('tahun_data'),
                        }

                        url = f"{self.base_url}/api/v2/tabel_bpjs_provkabkota"
                        response = await s.post(f'{url}',
                                               headers=headers,
                                               json=json_data,
                                               timeout=30)
                        response.raise_for_status()
                        datas = response.json().get('data')

                        file_name = f'table_bpjs_prov_{job.get("prov")}'
                        s3_path = f'{self.path}/{job.get("prov")}/{file_name}.json'

                        # os.makedirs(f'{self.path}/{job.get("prov")}', exist_ok=True)
                        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                        #     json.dump(datas, f, indent=2, ensure_ascii=False)
                        # self.log.success(f"success get data {file_name}")
                        # file_size = os.path.getsize(s3_path)

                        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
                        self.log.success(f"success upload data to s3 {self.path}")
                        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                        await self.meta_data(link=f'{self.base_url}/bpjs-kesehatan',
                                             s3_path=s3_path,
                                             file_size=file_size,
                                             file_name=file_name,
                                             subtitle=f"table_bpjs_prov_{job.get('prov')}",
                                             range_data=self.tahun)
                        self.log.success(f"success get meta_data {file_name}")

                        for data in datas:

                            kab_kota = re.sub('\W+','_',data['nama_daerah']).lower()

                            job_uhc_sub_giat = {
                                "prov":job.get('prov'),
                                "kab_kota":kab_kota,
                                "kode_ddn": data.get('kode_ddn'),
                                "tahun": job.get('tahun'),
                                "tahun_data": job.get('tahun_data')
                            }
                            self.output.put(json.dumps(job_uhc_sub_giat))
                            self.log.info(f'Success push {job_uhc_sub_giat} to beanstalk')
                            # quit()

                    except Exception as e:
                        traceback.print_exc()
                        self.log.error(f"Error : {e}")

            except Exception as e:
                # raise e
                self.input.exception_handler(e, action="release")
                self.log.info(f'failed process, job {job} released')


    async def dashboard_uhc_sub_giat(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            try:
                async with AsyncSession(impersonate="chrome") as s:
                    try:
                        headers = {

                            'x-sipdhub': await self.login_session(),
                        }

                        json_data = {
                            'kode_ddn': job.get('kode_ddn'),
                            'tahun': job.get('tahun'),
                            'tahun_data': job.get('tahun_data'),
                        }

                        url = f"{self.base_url}/api/v2/dashboard_uhc_sub_giat"
                        response = await s.post(f'{url}',
                                               headers=headers,
                                               json=json_data,
                                               timeout=30)
                        response.raise_for_status()
                        datas = response.json().get('data').get('uhc_sub_giat')

                        uhc_sub_giat = f'detail_anggaran_iuran_jaminan_kesehatan_{job.get("kab_kota")}'
                        file_name = f'detail_anggaran_{job.get("kab_kota")}'
                        s3_path = f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{uhc_sub_giat}/{file_name}.json'

                        # os.makedirs(f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{uhc_sub_giat}',exist_ok=True)
                        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                        #     json.dump(datas, f, indent=2, ensure_ascii=False)
                        # self.log.success(f"success get data {file_name}")
                        # file_size = os.path.getsize(s3_path)

                        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
                        self.log.success(f"success upload data to s3 {self.path}")
                        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                        await self.meta_data(link=f'{self.base_url}/bpjs-kesehatan',
                                             s3_path=s3_path,
                                             file_size=file_size,
                                             file_name=file_name,
                                             subtitle=f"Detail Anggaran Iuran Jaminan Kesehatan {job.get('prov')}",
                                             range_data=self.tahun)
                        self.log.success(f"success get meta_data {file_name}")

                        for data in datas:

                            kode_sub_giat = data.get('kode_sub_giat')

                            job_uhc_sro = {
                                "prov": job.get('prov'),
                                "kab_kota": job.get("kab_kota"),
                                "kode_ddn": data.get('kode_ddn'),
                                "kode_sub_giat":kode_sub_giat,
                                "uhc_sub_giat": uhc_sub_giat,
                                "tahun": job.get('tahun'),
                                "tahun_data": job.get('tahun_data')
                            }
                            self.output.put(json.dumps(job_uhc_sro))
                            self.log.info(f'Success push {job_uhc_sro} to beanstalk')
                            # quit()

                    except Exception as e:
                        self.log.error(f"Error : {e}")

            except Exception as e:
                # raise e
                self.input.exception_handler(e, action="release")
                self.log.info(f'failed process, job {job} released')

    async def dashboard_uhc_sro(self):
        jobs = self.input or [{}]
        for job in jobs:
            if not job:
                self.log.info("No jobs available")
                continue

            self.job = job
            try:
                async with AsyncSession(impersonate="chrome") as s:
                    try:
                        headers = {

                            'x-sipdhub': await self.login_session(),
                        }

                        json_data = {
                            'kode_ddn': job.get('kode_ddn'),
                            'kode_sub_giat': job.get('kode_sub_giat'),
                            'tahun': job.get('tahun'),
                            'tahun_data': job.get('tahun_data'),
                        }

                        url = f"{self.base_url}/api/v2/dashboard_uhc_sro"
                        response = await s.post(f'{url}',
                                               headers=headers,
                                               json=json_data,
                                               timeout=30)
                        response.raise_for_status()
                        datas = response.json().get('data').get('uhc_sro')

                        kode_sro = job.get('kode_sub_giat')
                        file_name = re.sub('\W+', '', kode_sro)
                        s3_path = f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("uhc_sub_giat")}/{file_name}/{file_name}.json'

                        # os.makedirs(
                        #     f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("uhc_sub_giat")}/{file_name}',
                        #     exist_ok=True)
                        # with open(f"{s3_path}", "w", encoding="utf-8") as f:
                        #     json.dump(datas, f, indent=2, ensure_ascii=False)
                        # self.log.success(f"success get data {file_name}")
                        # file_size = os.path.getsize(s3_path)

                        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
                        self.log.success(f"success upload data to s3 {self.path}")
                        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

                        await self.meta_data(link=f'{self.base_url}/bpjs-kesehatan',
                                             s3_path=s3_path,
                                             file_size=file_size,
                                             file_name=file_name,
                                             subtitle=f"Sub Rincian Objek Peningkatan Sarana dan Prasarana Disiplin Pegawai",
                                             range_data=self.tahun)
                        self.log.success(f"success get meta_data {file_name}")


                        # for data in datas:
                        #     kode_sro = data.get('kode_sub_giat')
                        #     nama_sub_giat = f'sub_rincian_objek_peningkatan_sarana_dan_prasarana_disiplin_pegawai'
                        #     file_name = re.sub('\W+', '', kode_sro)
                        #     s3_path = f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("uhc_sub_giat")}/{nama_sub_giat}/{file_name}.json'
                        #
                        #     os.makedirs(f'{self.path}/{job.get("prov")}/{job.get("kab_kota")}/{job.get("uhc_sub_giat")}/{nama_sub_giat}',
                        #                 exist_ok=True)
                        #     with open(f"{s3_path}", "w", encoding="utf-8") as f:
                        #         json.dump(data, f, indent=2, ensure_ascii=False)
                        #     self.log.success(f"success get data {file_name}")
                        #     file_size = os.path.getsize(s3_path)
                        #
                        #     await self.meta_data(link=f'{self.base_url}/bpjs-kesehatan',
                        #                          s3_path=s3_path,
                        #                          file_size=file_size,
                        #                          file_name=file_name,
                        #                          subtitle=f"Sub Rincian Objek Peningkatan Sarana dan Prasarana Disiplin Pegawai",
                        #                          range_data=self.tahun)
                        #     self.log.success(f"success get meta_data {file_name}")


                    except Exception as e:
                        self.log.error(f"Error : {e}")

            except Exception as e:
                # raise e
                self.input.exception_handler(e, action="release")
                self.log.info(f'failed process, job {job} released')

    async def meta_data(self,link,s3_path,file_size,file_name,range_data,subtitle=None):
            domain = urlparse(link).netloc

            metadata = self.metadata.generate(
                link=link,
                tags=[domain, 'statistik', 'kementerian'],
                source=domain,
                title="Data Kepesertaan BPJS Kesehatan per Wilayah",
                sub_title=subtitle,
                category="Kesehatan",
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