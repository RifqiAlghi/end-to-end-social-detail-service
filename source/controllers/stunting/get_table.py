import re
import json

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
        elif res.get('status') == '500':
            self.log.error('Failed load data')

        datas = res.get('data')
        file_name = f'table_stunting_nasional'
        s3_path = f'{self.path}/{file_name}.json'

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
            elif res.get('status') == '500':
                self.log.error('Failed load data')

            datas = res.get('data')
            file_name = f'table_stunting_prov_{job.get("prov")}'
            s3_path = f'{self.path}/{job.get("prov")}/{file_name}.json'

            filtered = [item for item in datas if item.get("kode_ddn1", "").startswith(job.get('kode_ddn'))]

            S3.upload_json(s3_path.replace("s3://datalake/", ""), filtered)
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