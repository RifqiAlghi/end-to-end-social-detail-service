"""
command running:

# get dashboard
python main.py crawler --mode=kemendagri --type=dashboard_depodik
python main.py crawler --mode=kemendagri --type=dashboard_dapodik_jumlah_anak_sekolah
python main.py crawler --mode=kemendagri --type=dashboard_dapodik_cross_analisis_ats_seprovinsi

# get tabel
python main.py --output=kemendagri_dapodik_nasional --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_dapodik_nasional
python main.py --output=kemendagri_dapodik_provinsi --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_dapodik_provinsi
python main.py --output=kemendagri_dapodik_kabupaten --destination=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303  crawler --mode=kemendagri --type=tabel_dapodik_kabupaten

# get detail table
python main.py --input=kemendagri_dapodik_nasional --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_detail_dapodik_nasional --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_dapodik_nasional
python main.py --input=kemendagri_dapodik_provinsi --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_detail_dapodik_provinsi --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_dapodik_provinsi
python main.py --input=kemendagri_dapodik_kabupaten --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_detail_dapodik_kabupaten --destination=beanstalk crawler --mode=kemendagri --type=detail_tabel_dapodik_kabupaten

# get sub rincian
python main.py --input=kemendagri_detail_dapodik_nasional --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_sub_rincian_dapodik_nasional --destination=beanstalk crawler --mode=kemendagri --type=sub_rincian_objek_nasional
python main.py --input=kemendagri_detail_dapodik_provinsi --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_sub_rincian_dapodik_provinsi --destination=beanstalk crawler --mode=kemendagri --type=sub_rincian_objek_provinsi
python main.py --input=kemendagri_detail_dapodik_kabupaten --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 --output=kemendagri_sub_rincian_dapodik_kabupaten --destination=beanstalk crawler --mode=kemendagri --type=sub_rincian_objek_kabupaten

# get sub sub rincian
python main.py --input=kemendagri_sub_rincian_dapodik_nasional --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 crawler --mode=kemendagri --type=sub_sub_rincian_objek_nasional
python main.py --input=kemendagri_sub_rincian_dapodik_provinsi --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 crawler --mode=kemendagri --type=sub_sub_rincian_objek_provinsi
python main.py --input=kemendagri_sub_rincian_dapodik_kabupaten --source=beanstalk --beanstalk-host=10.11.121.100 --beanstalk-port=11303 crawler --mode=kemendagri --type=sub_sub_rincian_objek_kabupaten

"""

from controllers import Controllers

class DepodikControllers(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def controllers(self):
        title = "Data Pokok Pendidikan (Dapodik)"
        category = "pendidikan"
        subtitle = 'Kementerian Pendidikan Dasar dan Menengah'
        tahun = self.config.get('data_year', 'TAHUN')
        tahun_data = self.config.get('data_year', 'TAHUN_DATA')
        link = f'{self.base_url}/dapodik'
        path = f's3://datalake/data/statistics/kemendagri/sipd_hub/kemendikdasmen/{tahun_data}'


        return title, category, subtitle, tahun, tahun_data, link, path