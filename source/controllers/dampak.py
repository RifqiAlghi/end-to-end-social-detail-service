import json
from curl_cffi.requests import AsyncSession
from controllers import Controllers


class BnpbDampak(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.BASE_URL = (
            "https://gis.bnpb.go.id/server/rest/services/"
            "thematic/MV_Bansor_Sumatera/MapServer/28/query"
        )

    async def arcgis_query(
        self,
        *,
        where: str,
        spatialRel: str,
        outFields: str = "*",
        returnDistinctValues: bool = False,
        outStatistics: list | None = None,
    ) -> dict:

        params = {
            "f": "json",
            "where": where,
            "outFields": outFields,
            "returnGeometry": "false",
            "spatialRel": spatialRel,
            "cacheHint": "true",
        }

        if returnDistinctValues:
            params["returnDistinctValues"] = "true"

        if outStatistics:
            params["outStatistics"] = json.dumps(outStatistics)

        async with AsyncSession(impersonate="chrome") as session:
            response = await session.get(
                self.BASE_URL,
                params=params,
                timeout=30,
            )
            response.raise_for_status()
            return response.json()


    async def main(self):

        resp_meninggal = await self.arcgis_query(
            where="1=1",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[
                {
                    "onStatisticField": "meninggal",
                    "outStatisticFieldName": "value",
                    "statisticType": "sum",
                }
            ],
        )

        resp_kabupaten = await self.arcgis_query(
            where="1=1",
            spatialRel="esriSpatialRelIntersects",
            outFields="kabupaten",
            returnDistinctValues=True,
        )

        resp_hilang = await self.arcgis_query(
            where="1=1",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[
                {
                    "onStatisticField": "hilang",
                    "outStatisticFieldName": "value",
                    "statisticType": "sum",
                }
            ],
        )

        resp_mengungsi = await self.arcgis_query(
            where="1=1",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[
                {
                    "onStatisticField": "mengungsi",
                    "outStatisticFieldName": "value",
                    "statisticType": "sum",
                }
            ],
        )

        resp_rumah_rusak = await self.arcgis_query(
            where="1=1",
            spatialRel="esriSpatialRelIntersects",
            outStatistics=[
                {
                    "onStatisticField": "mengungsi",
                    "outStatisticFieldName": "value",
                    "statisticType": "sum",
                }
            ],
        )

        total_meninggal = (
            resp_meninggal.get("features", [{}])[0]
            .get("attributes", {})
            .get("value", 0)
        )

        total_kab_kota_terdampak = len(
            resp_kabupaten.get("features", [])
        )

        total_hilang = (
            resp_hilang.get("features", [{}])[0]
            .get("attributes", {})
            .get("value", 0)
        )

        total_mengungsi = (
            resp_mengungsi.get("features", [{}])[0]
            .get("attributes", {})
            .get("value", 0)
        )

        total_rumah_rusak = (
            resp_rumah_rusak.get("features", [{}])[0]
            .get("attributes", {})
            .get("value", 0)
        )

        data = {
            "total_meninggal": total_meninggal,
            "total_kab_kota_terdampak": total_kab_kota_terdampak,
            "total_hilang":total_hilang,
            "total_mengungsi":total_mengungsi,
            "total_rumah_rusak":total_rumah_rusak
        }

        print(json.dumps(data, indent=2, ensure_ascii=False))
