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
        elif res.get('status') == '500':
            self.log.error(f'Data Failed to load error {res.get("status")}')

        datas = res.get('data')
        file_name = f'tabel_dapodik_nasional'
        path_data = f'{self.path}/nasional'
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

        S3.upload_json(s3_path.replace("s3://datalake/", ""), datas)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(
            link=self.link,
            s3_path=s3_path,
            file_size=file_size,
            file_name=file_name,
            subtitle=self.subtitle,
            range_data=f"{self.tahun_data}-{self.tahun}",
            title = self.title,
            category = self.category
            )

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