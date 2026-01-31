from helpers.http_client import CurlCffiAsyncClient

async def get_data(post_id: str):
    async with CurlCffiAsyncClient() as http_client:
        response = await http_client.get(
            url=f"https://tokapi-mobile-version.p.rapidapi.com/v1/post/{post_id}",
            params={"region": "GB"},
            headers={
                "x-rapidapi-key": "e14ef2aec8mshb6358bd7d69c202p12f9f1jsnb3aa5fd4568d",
                "x-rapidapi-host": "tokapi-mobile-version.p.rapidapi.com"
            }
        )
        return response.json()
