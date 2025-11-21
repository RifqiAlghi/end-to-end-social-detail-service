import asyncio
import json

from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta
from faker import Faker
from httpx import AsyncClient, Response
from loguru import logger



class DisphubService:
    def __init__(self):
        self.log = logger

    async def get_dashboard(self,token:str ,tahun,tahun_data,url):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'kode_ddn': '',
                'kode_prov': '',
                'tahun': tahun,
                'tahun_data': tahun_data,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e

    async def get_table_seprov(self,token:str ,tahun,tahun_data,url):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'tahun': tahun,
                'tahun_data': tahun_data,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e

    async def get_table_kabkota(self,token:str ,tahun,tahun_data,url,kode_ddn=''):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'kode_ddn': kode_ddn,
                'tahun': tahun,
                'tahun_data': tahun_data,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e

    async def get_sub_giat(self,token:str ,kode_ddn,tahun,tahun_data,url):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'kode_ddn': kode_ddn,
                'tahun': tahun,
                'tahun_data': tahun_data,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e


    async def get_sro(self,token:str ,kode_ddn,kode_sub_giat,tahun,tahun_data,url):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'kode_ddn': kode_ddn,
                'kode_sub_giat':kode_sub_giat,
                'tahun': tahun,
                'tahun_data': tahun_data,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e

    async def get_ssro(self,token:str ,kode_ddn,kode_sub_giat,kode_sro,tahun,url):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'kode_ddn': kode_ddn,
                'kode_sub_giat':kode_sub_giat,
                'kode_sro': kode_sro,
                'tahun': tahun,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e


    async def get_sub_giat_stunting(self,token:str ,kode_ddn,tahun_data,tahun,url):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = {
                'kode_prov': '',
                'kode_ddn': kode_ddn,
                'kode_sub_giat': '',
                'tahun': tahun,
                'tahun_data': tahun_data,
            }

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e

    async def get_json_optional(self,token:str,url:str,json_data:dict):
        try:
            headers = {
                'x-sipdhub': token,
            }

            json_data = json_data

            session: AsyncClient = AsyncClient()
            response: Response = await session.request(
                "POST",
                url=f"{url}",
                timeout=60,
                headers = headers,
                json=json_data,
            )
            return response.json()
        except Exception as e:
            raise e

# if __name__ == "__main__":
#     bluesky_service = BlueskyApp('http://localhost:8080/api/v1/bluesky/','cw')
#     print(
#         json.dumps(
#             asyncio.run(bluesky_service.get_login_session('rafarifandi','asoygeboy2!')), indent=4
#         )
#     )
    # print(
    #     json.dumps(
    #         asyncio.run(bluesky_service.get_keyword_posts(keyword="jokowi")), indent=4
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_account_posts(
    #                 account_id="did:plc:3wissskstb3hhion5c4jigzc"
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_posts_quote(
    #                 uri="at://did:plc:mymwxdm4zedrqufkotuxn72k/app.bsky.feed.post/3lal56ps2mk2o"
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_account_detail(
    #                 account_id="did:plc:zwwww3lsg4q23npkonivor5a"
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_account_posts_media(
    #                 account_id="did:plc:3wissskstb3hhion5c4jigzc"
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_account_followers(
    #                 account_id="did:plc:3wissskstb3hhion5c4jigzc",
    #                 limit=30,
    #                 cursor="3lass2ls2nl2u",
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_account_following(
    #                 account_id="did:plc:3wissskstb3hhion5c4jigzc",
    #                 limit=30,
    #                 # cursor="3lass2ls2nl2u",
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
    # print(
    #     json.dumps(
    #         asyncio.run(
    #             bluesky_service.get_post_replies(
    #                 uri="at://artcandee.bsky.social/app.bsky.feed.post/3ldgptotes22d",
    #             )
    #         ),
    #         indent=4,
    #     )
    # )
