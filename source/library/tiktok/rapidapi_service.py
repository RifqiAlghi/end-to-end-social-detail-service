import aiohttp
import requests

from faker import Faker


class RapidAPIService:
    def __init__(self):
        self.fake = Faker()

    def account_info_tiktok(self, account_id=None):
        url = f"https://tokapi-mobile-version.p.rapidapi.com/v1/user/{account_id}"

        headers = {
            "x-rapidapi-key": "e14ef2aec8mshb6358bd7d69c202p12f9f1jsnb3aa5fd4568d",
            "x-rapidapi-host": "tokapi-mobile-version.p.rapidapi.com"
        }
        return requests.get(url, headers=headers).json()

    def push_to_nsqd(self, nsqd_http_address, data, topic):
        url = f"{nsqd_http_address}/pub?topic={topic}"
        response = requests.post(url, data=data)
        if response.status_code == 200:
            print("Data berhasil dikirim ke nsqd.")
        else:
            print(f"Gagal mengirim data ke nsqd. Status code: {response.status_code}")

    async def get_rapid(self, url: str, querystring: dict, headers: dict):
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(
                        url=url, headers=headers, params=querystring
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        # print(
                        #     {
                        #         "status": response.status,
                        #         "message": f"Failed to fetch: {response.reason}",
                        #     }
                        # )
                        return None

            except aiohttp.ClientError as e:
                print({"status": "error", "message": str(e)})
                return None

    async def get_chache(self, user_id, platform, column):
        headers = {
            "accept": "application/json",
            "Content-Type": "application/json",
        }

        json_data = {
            "user_id": user_id,
            "platform": platform,
            "column": column,
            "limit": -1,
        }

        print(json_data)

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                        url="http://192.168.107.91:1970/socmed_user/user",
                        headers=headers,
                        json=json_data,
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(
                            {
                                "status": response.status,
                                "message": f"Failed to fetch: {response.reason}",
                            }
                        )
                        return None

            except aiohttp.ClientError as e:
                print({"status": "error", "message": str(e)})
                return None

    async def following_tiktok_time(self, user_id, offset):
        while True:
            url = f"https://tokapi-mobile-version.p.rapidapi.com/v1/user/{user_id}/followings"
            print(url)
            querystring = {"count": "200", "offset": offset, "ids_only": "0"}
            headers = {
                "x-rapidapi-key": "e14ef2aec8mshb6358bd7d69c202p12f9f1jsnb3aa5fd4568d",
                "x-rapidapi-host": "tokapi-mobile-version.p.rapidapi.com"
            }

            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get(
                            url=url, headers=headers, params=querystring
                    ) as response:
                        if response.status == 200:
                            return await response.json()
                        else:
                            print(
                                {
                                    "status": response.status,
                                    "message": f"Failed to fetch: {response.reason}",
                                }
                            )
                            return None

                except aiohttp.ClientError as e:
                    print({"status": "error", "message": str(e)})
                    return None

    async def followers_tiktok(self, user_id):
        while True:
            url = f"https://tokapi-mobile-version.p.rapidapi.com/v1/user/{user_id}/followers"
            querystring = {"count": "200", "offset": "0", "ids_only": "0"}
            headers = {
                "x-rapidapi-key": "e14ef2aec8mshb6358bd7d69c202p12f9f1jsnb3aa5fd4568d",
                "x-rapidapi-host": "tokapi-mobile-version.p.rapidapi.com"
            }

            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get(
                            url=url, headers=headers, params=querystring
                    ) as response:
                        if response.status == 200:
                            return await response.json()
                        else:
                            print(
                                {
                                    "status": response.status,
                                    "message": f"Failed to fetch: {response.reason}",
                                }
                            )
                            return None

                except aiohttp.ClientError as e:
                    print({"status": "error", "message": str(e)})
                    return None
