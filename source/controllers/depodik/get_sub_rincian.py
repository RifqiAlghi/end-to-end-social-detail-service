import json
import re

from s3 import S3
from controllers import Controllers

from controllers.depodik import DepodikControllers

class Depodik(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        title, category, subtitle, tahun, tahun_data, link, path = DepodikControllers().controllers()
        self.title = title
        self.category = category
        self.subtitle = subtitle
        self.tahun = tahun
        self.tahun_data = tahun_data
        self.link = link
        self.path = path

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

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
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

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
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
                job_sro = {
                    "kode_ddn": data.get('kode_ddn'),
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

            S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
            self.log.success(f"success upload data to s3 {self.path}")
            file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

            await self.meta_data(link=self.link,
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
                job_sro = {
                    "kode_ddn": data.get('kode_ddn'),
                    "kode_sro":data.get('kode_sro'),
                    "nama_sro":data.get("nama_sro"),
                    "kode_sub_giat": data.get('kode_sub_giat'),
                    "tahun": job.get('tahun'),
                    "path_data": path_data
                }
                self.output.put(json.dumps(job_sro))
                self.log.info(f'Success push {job_sro} to beanstalk')