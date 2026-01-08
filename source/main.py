import argparse
import asyncio

if __name__ == "__main__":
    argp = argparse.ArgumentParser()
    argp.add_argument("-c", "--config", dest="config", type=str, default="config.ini")
    argp.add_argument("-s", "--source", dest="source", type=str)
    argp.add_argument("-d", "--destination", dest="destination", type=str)
    argp.add_argument("-i", "--input", dest="input", type=str)
    argp.add_argument("-o", "--output", dest="output", type=str)
    
    argp.add_argument("--beanstalk-host", dest="beanstalk_host", type=str)
    argp.add_argument("--beanstalk-port", dest="beanstalk_port", type=int)
    argp.add_argument("--bootstrap-servers", dest="bootstrap_servers", type=str)
    argp.add_argument("--nsqd-http-address", dest="nsqd_http_address", type=str)
    argp.add_argument("--rabbit-host", dest="rabbit_host", type=str)
    argp.add_argument("--rabbit-port", dest="rabbit_port", type=str)
    argp.add_argument("--rabbit-username", dest="rabbit_username", type=str)
    argp.add_argument("--rabbit-password", dest="rabbit_password", type=str)
    argp.add_argument("--rabbit-virtual-host", dest="rabbit_virtual_host", type=str)
    argp.add_argument("--rabbit-exchange", dest="exchange", type=str)
    argp.add_argument("--rabbit-routing-keys", dest="routing_keys", type=str)


    argp_sub = argp.add_subparsers(title="action", help="-h / --help to see usage")

    argp_crawler = argp_sub.add_parser("crawler")
    argp_crawler.set_defaults(which="crawler")
    argp_crawler.add_argument("--mode", dest="mode", type=str)
    argp_crawler.add_argument("--type", dest="type", type=str)
    

    args = argp.parse_args()
    
    if args.which == "crawler":
        if args.mode == "kemendagri":
            if args.type == 'dashboard_uhc':
                from controllers.crawler_bpjs_kesehatan import BpjsKesehatan
                c = BpjsKesehatan(**args.__dict__)
                asyncio.run(c.dashboard_uhc())

            elif args.type == 'table_bpjs_seprov':
                from controllers.crawler_bpjs_kesehatan import BpjsKesehatan
                c = BpjsKesehatan(**args.__dict__)
                asyncio.run(c.table_bpjs_seprov())

            elif args.type == 'tabel_bpjs_provkabkota':
                from controllers.crawler_bpjs_kesehatan import BpjsKesehatan
                c = BpjsKesehatan(**args.__dict__)
                asyncio.run(c.tabel_bpjs_provkabkota())

            elif args.type == 'dashboard_uhc_sub_giat':
                from controllers.crawler_bpjs_kesehatan import BpjsKesehatan
                c = BpjsKesehatan(**args.__dict__)
                asyncio.run(c.dashboard_uhc_sub_giat())

            elif args.type == 'dashboard_uhc_sro':
                from controllers.crawler_bpjs_kesehatan import BpjsKesehatan
                c = BpjsKesehatan(**args.__dict__)
                asyncio.run(c.dashboard_uhc_sro())



            elif args.type == 'dashboard_kemiskinan_ekstrim':
                from controllers.crawler_kemiskinan_ekstrim import KemiskinanEkstrim
                c = KemiskinanEkstrim(**args.__dict__)
                asyncio.run(c.dashboard_kemiskinan_ekstrim())

            elif args.type == 'table_kemiskinan_seprov':
                from controllers.crawler_kemiskinan_ekstrim import KemiskinanEkstrim
                c = KemiskinanEkstrim(**args.__dict__)
                asyncio.run(c.tabel_ke_seprovinsi())
            #
            elif args.type == 'tabel_kemiskinan_provkabkota':
                from controllers.crawler_kemiskinan_ekstrim import KemiskinanEkstrim
                c = KemiskinanEkstrim(**args.__dict__)
                asyncio.run(c.tabel_ke_provkabkota())
            #
            elif args.type == 'dashboard_kemiskinan_sub_giat':
                from controllers.crawler_kemiskinan_ekstrim import KemiskinanEkstrim
                c = KemiskinanEkstrim(**args.__dict__)
                asyncio.run(c.dashboard_sub_giat())
            #
            elif args.type == 'dashboard_kemiskinan_sro':
                from controllers.crawler_kemiskinan_ekstrim import KemiskinanEkstrim
                c = KemiskinanEkstrim(**args.__dict__)
                asyncio.run(c.dashboard_sro())

            elif args.type == 'dashboard_kemiskinan_ssro':
                from controllers.crawler_kemiskinan_ekstrim import KemiskinanEkstrim
                c = KemiskinanEkstrim(**args.__dict__)
                asyncio.run(c.dashboard_ssro())


            # STUNTING
            # get dashboard
            elif args.type == 'dashboard_stunting':
                from controllers.stunting.get_dashboard import Stunting
                c = Stunting(**args.__dict__)
                asyncio.run(c.dashboard_beresiko_stunting())

            # get table
            elif args.type == 'tabel_stunting_seprov':
                from controllers.stunting.get_table import Stunting
                c = Stunting(**args.__dict__)
                asyncio.run(c.tabel_seprovinsi())

            elif args.type == 'tabel_stunting_provkabkota':
                from controllers.stunting.get_table import Stunting
                c = Stunting(**args.__dict__)
                asyncio.run(c.tabel_provkabkota())

            # get detail table
            elif args.type == 'detail_tabel_seprov':
                from controllers.stunting.get_detail_table import Stunting
                c = Stunting(**args.__dict__)
                asyncio.run(c.detail_tabel_seprovinsi())

            elif args.type == 'detail_tabel_provkabkota':
                from controllers.stunting.get_detail_table import Stunting
                c = Stunting(**args.__dict__)
                asyncio.run(c.detail_tabel_provkabkota())

            # get sub rincian
            elif args.type == 'sub_rincian':
                from controllers.stunting.get_sub_rincian import Stunting
                c = Stunting(**args.__dict__)
                asyncio.run(c.sub_rincian())


            # DEPODIK
            # get dashboard
            elif args.type == 'dashboard_depodik':
                from controllers.depodik.get_dashboard import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.dashboard_dapodik())

            elif args.type == 'dashboard_dapodik_jumlah_anak_sekolah':
                from controllers.depodik.get_dashboard import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.dashboard_dapodik_jumlah_anak_sekolah())

            elif args.type == 'dashboard_dapodik_cross_analisis_ats_seprovinsi':
                from controllers.depodik.get_dashboard import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.dashboard_dapodik_cross_analisis_ats_seprovinsi())

            # get table
            elif args.type == 'tabel_dapodik_nasional':
                from controllers.depodik.get_table import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.tabel_dapodik_nasional())

            elif args.type == 'tabel_dapodik_provinsi':
                from controllers.depodik.get_table import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.tabel_dapodik_provinsi())

            elif args.type == 'tabel_dapodik_kabupaten':
                from controllers.depodik.get_table import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.tabel_dapodik_kabupaten())

            # get detail table
            elif args.type == 'detail_tabel_dapodik_nasional':
                from controllers.depodik.get_detail_table import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.detail_tabel_dapodik_nasional())

            elif args.type == 'detail_tabel_dapodik_provinsi':
                from controllers.depodik.get_detail_table import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.detail_tabel_dapodik_provinsi())

            elif args.type == 'detail_tabel_dapodik_kabupaten':
                from controllers.depodik.get_detail_table import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.detail_tabel_dapodik_kabupaten())

            # get sub rincian
            elif args.type == 'sub_rincian_objek_nasional':
                from controllers.depodik.get_sub_rincian import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.sub_rincian_objek_())

            elif args.type == 'sub_rincian_objek_provinsi':
                from controllers.depodik.get_sub_rincian import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.sub_rincian_objek_provinsi())

            elif args.type == 'sub_rincian_objek_kabupaten':
                from controllers.depodik.get_sub_rincian import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.sub_rincian_objek_kabupaten())

            # get sub sub rincian
            elif args.type == 'sub_sub_rincian_objek_nasional':
                from controllers.depodik.get_sub_sub_rincian_object import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.sub_sub_rincian_objek_())

            elif args.type == 'sub_sub_rincian_objek_provinsi':
                from controllers.depodik.get_sub_sub_rincian_object import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.sub_sub_rincian_objek_provinsi())

            elif args.type == 'sub_sub_rincian_objek_kabupaten':
                from controllers.depodik.get_sub_sub_rincian_object import Depodik
                c = Depodik(**args.__dict__)
                asyncio.run(c.sub_sub_rincian_objek_kabupaten())