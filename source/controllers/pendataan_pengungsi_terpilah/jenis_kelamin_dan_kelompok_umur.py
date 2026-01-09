import json
import httpx
import pandas as pd
import io
from s3 import S3

from rabbitmq.rabbitmq import RabbitMQ
from helpers.metadata import Metadata
from curl_cffi.requests import AsyncSession
from controllers import Controllers


class JenisKelaminDanKelompokUmur(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.BASE_URL = (
            "https://services5.arcgis.com/aQMqya7Haac8J82d/arcgis/rest/services/"
            "survey123_6892e471b0ea4921aa4682468efdab3a_results/FeatureServer/0/query"
        )
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()

    async def arcgis_query(
        self,
        *,
        where: str,
        spatialRel: str,
        outFields: str = "*",
        returnDistinctValues: bool = False,
        outStatistics: list | None = None,
        returnGeometry: bool = False,
        groupByFieldsForStatistics: str | None = None,
        orderByFields: str | None = None,
        resultOffset: int | None = None,
        resultRecordCount: int | None = None,
    ) -> dict:

        params = {
            "f": "json",
            "where": where,
            "outFields": outFields,
            "returnGeometry": "true" if returnGeometry else "false",
            "spatialRel": spatialRel,
            "cacheHint": "false",
        }

        if returnDistinctValues:
            params["returnDistinctValues"] = "true"
        if outStatistics:
            params["outStatistics"] = json.dumps(outStatistics)
        if groupByFieldsForStatistics:
            params["groupByFieldsForStatistics"] = groupByFieldsForStatistics
        if orderByFields:
            params["orderByFields"] = orderByFields
        if resultOffset is not None:
            params["resultOffset"] = resultOffset
        if resultRecordCount is not None:
            params["resultRecordCount"] = resultRecordCount

        async with AsyncSession(impersonate="chrome") as session:
            response = await session.get(
                self.BASE_URL,
                params=params,
                timeout=30,
            )
            response.raise_for_status()
            return response.json()

    @staticmethod
    def safe_get_stat(response: dict, key: str, default: int = 0) -> int:
        features = response.get("features", [])
        if not features:
            return default
        return features[0].get("attributes", {}).get(key, default)

    async def get_dashboard(self):

        # --- Statistik total pengungsi & per jenis kelamin ---
        resp_pengungsi = await self.arcgis_query(
            where="(_33_jml_pengungsi_bayi_1_tahun >= 0) AND (_39_jml_total_pengungsi_anak >= 0)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[
                {"onStatisticField":"_321_jml_total_pengungsi","outStatisticFieldName":"SUM__321_JML_TOTAL_PENGUNGSI","statisticType":"sum"},
                {"onStatisticField":"_320_jml_pengungsi_perempuan","outStatisticFieldName":"SUM__320_JML_PENGUNGSI_PEREMPUAN","statisticType":"sum"},
                {"onStatisticField":"_319_jml_pengungsi_laki_laki","outStatisticFieldName":"SUM__319_JML_PENGUNGSI_LAKI_LAKI","statisticType":"sum"},
            ],
        )

        # --- Statistik rumah tangga ---
        resp_juml_rumah_tangga = await self.arcgis_query(
            where="(_33_jml_pengungsi_bayi_1_tahun >= 0) AND (_39_jml_total_pengungsi_anak >= 0) "
                  "AND (_312_jml_total_pengungsi_remaja >= 0) AND (_315_jml_total_pengungsi_dewasa >= 0) "
                  "AND (_318_jml_total_pengungsi_lansia >= 0)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[{"onStatisticField":"_322_jml_rumah_tangga_kk","outStatisticFieldName":"SUM__322_JML_RUMAH_TANGGA_KK","statisticType":"sum"}],
        )

        # --- Statistik jumlah titik pengungsi ---
        resp_juml_titik_pengungsi = await self.arcgis_query(
            where="(_321_jml_total_pengungsi >= 0)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[{"onStatisticField":"objectid","outStatisticFieldName":"COUNT_OBJECTID","statisticType":"count"}],
        )

        # --- Statistik jumlah kabupaten/kota ---
        resp_juml_kabupaten_kota = await self.arcgis_query(
            where="(_321_jml_total_pengungsi BETWEEN 4 AND 10540) "
                  "AND (_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) "
                  "AND (_36_jml_pengungsi_balita_12_59 BETWEEN 0 AND 3015) "
                  "AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000) "
                  "AND (_312_jml_total_pengungsi_remaja BETWEEN 0 AND 2000) "
                  "AND (_315_jml_total_pengungsi_dewasa BETWEEN 0 AND 7000) "
                  "AND (_318_jml_total_pengungsi_lansia BETWEEN 0 AND 497)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[{"onStatisticField":"_25_kabupaten","outStatisticFieldName":"COUNT__25_KABUPATEN","statisticType":"count"}],
            returnDistinctValues=True
        )

        # --- Statistik jumlah kecamatan ---
        resp_juml_kecamatan = await self.arcgis_query(
            where="(_321_jml_total_pengungsi BETWEEN 4 AND 10540) "
                  "AND (_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) "
                  "AND (_36_jml_pengungsi_balita_12_59 BETWEEN 0 AND 3015) "
                  "AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000) "
                  "AND (_312_jml_total_pengungsi_remaja BETWEEN 0 AND 2000) "
                  "AND (_315_jml_total_pengungsi_dewasa BETWEEN 0 AND 7000) "
                  "AND (_318_jml_total_pengungsi_lansia BETWEEN 0 AND 497)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[{"onStatisticField":"_26_kecamatan","outStatisticFieldName":"COUNT__26_KECAMATAN","statisticType":"count"}],
            returnDistinctValues=True
        )

        # --- Statistik jumlah desa/kelurahan ---
        resp_juml_desa = await self.arcgis_query(
            where="(_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[{"onStatisticField":"_27_desa","outStatisticFieldName":"COUNT__27_DESA","statisticType":"count"}],
            returnDistinctValues=True
        )

        # --- Statistik jumlah pengungsi per kelompok umur ---
        resp_juml_kelompok_umur = await self.arcgis_query(
            where="(_321_jml_total_pengungsi BETWEEN 4 AND 10540) "
                  "AND (_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) "
                  "AND (_36_jml_pengungsi_balita_12_59 BETWEEN 0 AND 3015) "
                  "AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000) "
                  "AND (_312_jml_total_pengungsi_remaja BETWEEN 0 AND 2000) "
                  "AND (_315_jml_total_pengungsi_dewasa BETWEEN 0 AND 7000) "
                  "AND (_318_jml_total_pengungsi_lansia BETWEEN 0 AND 497)",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[
                {"onStatisticField":"_33_jml_pengungsi_bayi_1_tahun","outStatisticFieldName":"SUM__33_JML_PENGUNGSI_BAYI_1_TAHUN","statisticType":"sum"},
                {"onStatisticField":"_36_jml_pengungsi_balita_12_59","outStatisticFieldName":"SUM__36_JML_PENGUNGSI_BALITA_12_59","statisticType":"sum"},
                {"onStatisticField":"_39_jml_total_pengungsi_anak","outStatisticFieldName":"SUM__39_JML_TOTAL_PENGUNGSI_ANAK","statisticType":"sum"},
                {"onStatisticField":"_312_jml_total_pengungsi_remaja","outStatisticFieldName":"SUM__312_JML_TOTAL_PENGUNGSI_REMAJA","statisticType":"sum"},
                {"onStatisticField":"_315_jml_total_pengungsi_dewasa","outStatisticFieldName":"SUM__315_JML_TOTAL_PENGUNGSI_DEWASA","statisticType":"sum"},
                {"onStatisticField":"_318_jml_total_pengungsi_lansia","outStatisticFieldName":"SUM__318_JML_TOTAL_PENGUNGSI_LANSIA","statisticType":"sum"},
            ],
        )

        # --- Statistik jumlah pengungsi per kabupaten dengan koordinat ---
        resp_titik_pengungsi = await self.arcgis_query(
            where="(_321_jml_total_pengungsi BETWEEN 4 AND 10540) "
                  "AND (_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) "
                  "AND (_36_jml_pengungsi_balita_12_59 BETWEEN 0 AND 3015) "
                  "AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000) "
                  "AND (_312_jml_total_pengungsi_remaja BETWEEN 0 AND 2000) "
                  "AND (_315_jml_total_pengungsi_dewasa BETWEEN 0 AND 7000) "
                  "AND (_318_jml_total_pengungsi_lansia BETWEEN 0 AND 497)",
            spatialRel="esriSpatialRelIntersects",
            groupByFieldsForStatistics="_25_kabupaten",
            outStatistics=[{"onStatisticField":"_25_kabupaten","outStatisticFieldName":"COUNT__25_KABUPATEN","statisticType":"count"},
                           {"statisticType":"EnvelopeAggregate"}],
            orderByFields="_25_kabupaten ASC",
            resultOffset=0,
            resultRecordCount=1000,
            returnGeometry=False
        )

        # --- Statistik jumlah pengungsi per kabupaten (terurut terbanyak) ---
        resp_jumlah_pengungsi = await self.arcgis_query(
            where="(_321_jml_total_pengungsi BETWEEN 4 AND 10540) "
                  "AND (_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) "
                  "AND (_36_jml_pengungsi_balita_12_59 BETWEEN 0 AND 3015) "
                  "AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000) "
                  "AND (_312_jml_total_pengungsi_remaja BETWEEN 0 AND 2000) "
                  "AND (_315_jml_total_pengungsi_dewasa BETWEEN 0 AND 7000) "
                  "AND (_318_jml_total_pengungsi_lansia BETWEEN 0 AND 497)",
            spatialRel="esriSpatialRelIntersects",
            groupByFieldsForStatistics="_25_kabupaten",
            outStatistics=[{"onStatisticField":"_321_jml_total_pengungsi","outStatisticFieldName":"SUM__321_JML_TOTAL_PENGUNGSI","statisticType":"sum"}],
            orderByFields="SUM__321_JML_TOTAL_PENGUNGSI DESC",
            resultRecordCount=1000,
            returnGeometry=False
        )

        # --- Statistik jumlah rumah tangga per kabupaten (terurut terbanyak) ---
        resp_jumlah_rumah_tangga = await self.arcgis_query(
            where="(_321_jml_total_pengungsi BETWEEN 4 AND 10540) "
                  "AND (_33_jml_pengungsi_bayi_1_tahun BETWEEN 0 AND 140) "
                  "AND (_36_jml_pengungsi_balita_12_59 BETWEEN 0 AND 3015) "
                  "AND (_39_jml_total_pengungsi_anak BETWEEN 0 AND 1000) "
                  "AND (_312_jml_total_pengungsi_remaja BETWEEN 0 AND 2000) "
                  "AND (_315_jml_total_pengungsi_dewasa BETWEEN 0 AND 7000) "
                  "AND (_318_jml_total_pengungsi_lansia BETWEEN 0 AND 497)",
            spatialRel="esriSpatialRelIntersects",
            groupByFieldsForStatistics="_25_kabupaten",
            outStatistics=[{"onStatisticField":"_322_jml_rumah_tangga_kk","outStatisticFieldName":"SUM__322_JML_RUMAH_TANGGA_KK","statisticType":"sum"}],
            orderByFields="SUM__322_JML_RUMAH_TANGGA_KK DESC",
            resultRecordCount=1000,
            returnGeometry=False
        )

        # --- Ambil data statistik dengan aman ---
        jumlah_titik_pengungsi = self.safe_get_stat(resp_juml_titik_pengungsi, "COUNT_OBJECTID")
        total = self.safe_get_stat(resp_pengungsi, "SUM__321_JML_TOTAL_PENGUNGSI")
        perempuan = self.safe_get_stat(resp_pengungsi, "SUM__320_JML_PENGUNGSI_PEREMPUAN")
        laki = self.safe_get_stat(resp_pengungsi, "SUM__319_JML_PENGUNGSI_LAKI_LAKI")
        jumlah_rumah_tangga = self.safe_get_stat(resp_juml_rumah_tangga, "SUM__322_JML_RUMAH_TANGGA_KK")
        jumlah_kab_kota = self.safe_get_stat(resp_juml_kabupaten_kota, "COUNT__25_KABUPATEN")
        jumlah_kecamatan = self.safe_get_stat(resp_juml_kecamatan, "COUNT__26_KECAMATAN")
        jumlah_desa = self.safe_get_stat(resp_juml_desa, "COUNT__27_DESA")

        # --- Data per kelompok umur ---
        jumlah_bayi = self.safe_get_stat(resp_juml_kelompok_umur, "SUM__33_JML_PENGUNGSI_BAYI_1_TAHUN")
        jumlah_balita = self.safe_get_stat(resp_juml_kelompok_umur, "SUM__36_JML_PENGUNGSI_BALITA_12_59")
        jumlah_anak = self.safe_get_stat(resp_juml_kelompok_umur, "SUM__39_JML_TOTAL_PENGUNGSI_ANAK")
        jumlah_remaja = self.safe_get_stat(resp_juml_kelompok_umur, "SUM__312_JML_TOTAL_PENGUNGSI_REMAJA")
        jumlah_dewasa = self.safe_get_stat(resp_juml_kelompok_umur, "SUM__315_JML_TOTAL_PENGUNGSI_DEWASA")
        jumlah_lansia = self.safe_get_stat(resp_juml_kelompok_umur, "SUM__318_JML_TOTAL_PENGUNGSI_LANSIA")

        # --- Data jumlah pengungsi per kabupaten dengan koordinat ---
        titik_pengungsi = []
        for feature in resp_titik_pengungsi.get("features", []):
            attrs = feature.get("attributes", {})
            geom = feature.get("aggregateGeometries", {}).get("extent", {})
            titik_pengungsi.append({
                "kabupaten": attrs.get("_25_kabupaten", ""),
                "jumlah": attrs.get("COUNT__25_KABUPATEN", 0),
                "extent": geom
            })

        # --- Data jumlah pengungsi per kabupaten (terurut terbanyak) ---
        jumlah_pengungsi = []
        for feature in resp_jumlah_pengungsi.get("features", []):
            attrs = feature.get("attributes", {})
            jumlah_pengungsi.append({
                "kabupaten": attrs.get("_25_kabupaten", ""),
                "jumlah_pengungsi": attrs.get("SUM__321_JML_TOTAL_PENGUNGSI", 0)
            })

        # --- Data jumlah rumah tangga per kabupaten (terurut terbanyak) ---
        jumlah_ruta = []
        for feature in resp_jumlah_rumah_tangga.get("features", []):
            attrs = feature.get("attributes", {})
            jumlah_ruta.append({
                "kabupaten": attrs.get("_25_kabupaten", ""),
                "jumlah_rumah_tangga": attrs.get("SUM__322_JML_RUMAH_TANGGA_KK", 0)
            })

        data = {
            "total_keseluruhan":{
                "jumlah_titik_pengungsi": jumlah_titik_pengungsi,
                "total_pengungsi": total,
                "pengungsi_laki_laki": laki,
                "pengungsi_perempuan": perempuan,
                "jumlah_rumah_tangga": jumlah_rumah_tangga,
                "jumlah_kabupaten_kota": jumlah_kab_kota,
                "jumlah_kecamatan": jumlah_kecamatan,
                "jumlah_desa": jumlah_desa},
            "Kelompok_umur":{
                "jumlah_bayi": jumlah_bayi,
                "jumlah_balita": jumlah_balita,
                "jumlah_anak": jumlah_anak,
                "jumlah_remaja": jumlah_remaja,
                "jumlah_dewasa": jumlah_dewasa,
                "jumlah_lansia": jumlah_lansia},
            "jumlah_pengungsi": jumlah_pengungsi,
            "titik_pengungsi": titik_pengungsi,
            "jumlah_ruta": jumlah_ruta,
        }

        # print(json.dumps(data, indent=2, ensure_ascii=False))
        return data

    async def get_bnpb_excel_bytes(self):
        url = "https://services5.arcgis.com/aQMqya7Haac8J82d/arcgis/rest/services/survey123_6892e471b0ea4921aa4682468efdab3a_results/FeatureServer/0/query?where=1=1&outFields=*&f=json"
        base_attachment_url = "https://services5.arcgis.com/aQMqya7Haac8J82d/arcgis/rest/services/survey123_6892e471b0ea4921aa4682468efdab3a_results/FeatureServer/0/{}/attachments/{}"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=30.0)
                response.raise_for_status()
                data = response.json()

            if 'features' in data:
                df = pd.DataFrame([f['attributes'] for f in data['features']])

                def generate_attachment_url(obj_id):
                    if pd.isna(obj_id): return ""
                    obj_id_int = int(obj_id)

                    # Logika Pengurang Terakhir yang Anda Berikan
                    if obj_id_int >= 279:
                        p = 73
                    elif obj_id_int >= 249:
                        p = 72
                    elif obj_id_int >= 232:
                        p = 71
                    elif obj_id_int >= 213:
                        p = 69
                    elif obj_id_int >= 195:
                        p = 68
                    elif obj_id_int >= 170:
                        p = 67
                    elif obj_id_int >= 160:
                        p = 66
                    elif obj_id_int >= 152:
                        p = 65
                    elif obj_id_int >= 146:
                        p = 64
                    elif obj_id_int >= 139:
                        p = 62
                    elif obj_id_int >= 123:
                        p = 61
                    elif obj_id_int >= 119:
                        p = 59
                    elif obj_id_int >= 106:
                        p = 58
                    elif obj_id_int >= 96:
                        p = 57
                    elif obj_id_int >= 93:
                        p = 56
                    elif obj_id_int >= 90:
                        p = 55
                    elif obj_id_int >= 83:
                        p = 54
                    elif obj_id_int >= 80:
                        p = 48
                    elif 73 < obj_id_int <= 79:
                        return base_attachment_url.format(obj_id_int, 33 - (79 - obj_id_int))
                    elif obj_id_int >= 52:
                        p = 44
                    elif obj_id_int >= 50:
                        p = 41
                    elif obj_id_int <= 49:
                        p = 40
                    else:
                        p = 40

                    image_id = obj_id_int - p
                    return base_attachment_url.format(obj_id_int, image_id)

                df['logo'] = df['objectid'].apply(generate_attachment_url)

                # --- BAGIAN MENGAMBIL BYTE SAJA ---
                output = io.BytesIO()  # Membuat buffer di memori

                # Simpan dataframe ke buffer (bukan ke file fisik)
                with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                    df.to_excel(writer, index=False)

                excel_bytes = output.getvalue()  # Mendapatkan byte data
                output.close()

                print(f"Berhasil mengambil data dalam bentuk bytes. Ukuran: {len(excel_bytes)} bytes")
                return excel_bytes  # Mengembalikan data dalam bentuk bytes

        except Exception as e:
            print(f"Terjadi kesalahan: {e}")
            return None

    async def main(self):
        dashboard = await self.get_dashboard()
        excel = await self.get_bnpb_excel_bytes()
        if not excel:
            raise ValueError("Excel bytes kosong, upload dibatalkan")

        destination_ = f"s3://datalake/data/statistics/gis/pendataan_pengungsi_terpilah/data_terpilah/data_terpilah.xlsx"
        destination = destination_.replace("s3://datalake/", "")

        try:
            S3.upload(body=excel, destination=destination)
            file_size = S3.get_file_size(destination)
            self.log.success(f"✅ Success upload data to s3: {destination}")
        except Exception as e:
            self.log.error(f"❌ Gagal upload ke S3: {e}")
            raise

        metadata = self.metadata.generate(
            link="https://gis.bnpb.go.id/bansorsumatera2025/",
            tags=['bnpb', 'statistik', 'pemerintah'],
            source='gis.bnpb.go.id',
            title='Rekapitulasi Terdampak Bencana Banjir dan Longsor Provinsi Aceh, Sumatera Utara, dan Sumuatera Barat',
            category='bencana',
            sub_category='Jenis Kelamin dan Kelompok Umur',
            path_data=[destination_,
                       "sc-bnpb"],
            path=[destination_,
                  "sc-bnpb"],
            region='Indonesia',
            level='provinsi',
            schedule_interval='daily',
            crawl_method='API',
            content_type=['xlsx'],
            file_size=file_size
        )

        message = json.dumps(metadata)
        self.rabbit.send('portal.request', 'portal.request.se', message)
        self.log.success(f"success send metadata to rabbitmq")

        print(dashboard)
        self.output.put(str.encode(json.dumps(dashboard)))
        self.log.success(f'success send raw data to kafka topic sc-bnpb')


        # print(json.dumps(metadata,indent=3))
