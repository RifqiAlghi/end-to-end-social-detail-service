import json
import re

from s3 import S3
from controllers import Controllers
from controllers.stunting import StuntingControllers

class Stunting(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        title, category, subtitle, tahun, tahun_data, link, path = StuntingControllers().controllers()
        self.title = title
        self.category = category
        self.subtitle = subtitle
        self.tahun = tahun
        self.tahun_data = tahun_data
        self.link = link
        self.path = path

    async def detail_tabel_seprovinsi(self):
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

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=f'{self.link}',
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}",
                                 title=self.title,
                                 category=self.category
                                 )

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

    @Controllers.async_retry(delay=20)   # <-- ini dia dipakai sebagai decorator
    async def detail_tabel_provkabkota(self):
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

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=f'{self.link}',
                                 s3_path=s3_path,
                                 file_size=file_size,
                                 file_name=file_name,
                                 subtitle=self.subtitle,
                                 range_data=f"{self.tahun_data}-{self.tahun}",
                                 title=self.title,
                                 category=self.category
                                 )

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