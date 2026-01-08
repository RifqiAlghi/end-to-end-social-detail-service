"""
command running:
# dashboard
python main.py crawler --mode=kemendagri --type=dashboard_stunting

# tabel
python main.py --output=kemendagri_stunting_prov --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_stunting_seprov
python main.py --input=kemendagri_stunting_prov --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_stunting_provkabkota --destination=beanstalk crawler --mode=kemendagri --type=tabel_stunting_provkabkota

# detail tabel
python main.py --input=kemendagri_stunting_provkabkota --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_stunting_detail_anggaran --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_seprov
python main.py --input=kemendagri_stunting_detail_anggaran --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_stunting_sub_rincian --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_provkabkota

# sub rincian
python main.py --input=kemendagri_stunting_sub_rincian --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 crawler --mode=kemendagri --type=sub_rincian

"""

from controllers import Controllers

class StuntingControllers(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    def controllers(self):
        title = "Data Keluarga Miskin Ekstrem per Wilayah"
        category = "Ekonomi"
        subtitle = 'Kementerian Kependudukan dan Pembangunan Keluarga'
        tahun = self.config.get('data_year', 'TAHUN')
        tahun_data = self.config.get('data_year', 'TAHUN_DATA')
        link = f'{self.base_url}/keluarga-beresiko-stunting'
        path = f's3://datalake/data/statistics/kemendagri/sipd_hub/bkkbn/{tahun_data}/nasional'


        return title, category, subtitle, tahun, tahun_data, link, path