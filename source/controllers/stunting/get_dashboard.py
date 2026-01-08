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

        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
        self.log.success(f"success upload data to s3 {self.path}")
        file_size = S3.get_file_size(s3_path.replace("s3://datalake/", ""))

        await self.meta_data(
            link=f'{self.link}',
            s3_path=s3_path,
            file_size=file_size,
            file_name=file_name,
            subtitle=self.subtitle,
            range_data=f"{self.tahun_data}-{self.tahun}",
            title=self.title,
            category=self.category
            )