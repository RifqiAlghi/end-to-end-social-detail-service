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
        elif res.get('status') == '500':
            self.log.error('Failed load data')

        data = res.get('data')
        data["tahun_data"] = self.tahun_data
        data["tahun_anggaran"] = self.tahun

        file_name = f"dashboard_depodik"
        s3_path = f'{self.path}/{file_name}.json'

        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(
            link=self.link,
            s3_path=s3_path,
            file_size=file_size,
            file_name=file_name,
            subtitle=self.subtitle,
            range_data=f"{self.tahun_data}-{self.tahun}",
            title=self.title,
            category=self.category
            )

    async def dashboard_dapodik_jumlah_anak_sekolah(self):

        url = f"{self.base_url}/api/v2/dashboard_dapodik_jumlah_anak_sekolah"
        json_data = {
                'kode_prov': '00',
                'tahun_data': f'{self.tahun_data}',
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
        elif res.get('status') == '500':
            self.log.error('Failed load data')

        datas = {
            "tahun_data": self.tahun_data,
            "tahun_anggaran": self.tahun,
            "data": res.get('data')
        }

        file_name = f"dashboard_dapodik_jumlah_anak_sekolah"
        s3_path = f'{self.path}/{file_name}.json'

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
            title=self.title,
            category=self.category
        )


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
        elif res.get('status') == '500':
            self.log.error('Failed load data')

        datas = res.get('data')
        file_name = f'dashboard_dapodik_cross_analisis_ats_seprovinsi'
        s3_path = f'{self.path}/{file_name}.json'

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