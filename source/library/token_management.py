import asyncio
from faker import Faker
from motor.motor_asyncio import AsyncIOMotorClient
from httpx import AsyncClient, Response
from loguru import logger
from datetime import datetime



class TokenManagement:

    def __init__(self):
        self.client = AsyncIOMotorClient('mongodb://sniff:5n1ff%2540m0ng90@192.168.20.191:27017/?authSource=scrapper-engineer')
        self.db = self.client['scrapper-engineer']
        self.collection = self.db['sipdhob_kemendagri']
        self.faker = Faker()
        self.base_url = "https://sipdhub.kemendagri.go.id"


    async def get_login_session(self,email,password):
        try:
            url = f"{self.base_url}/api/login"
            logger.info(f"Get session login")

            async with AsyncClient(timeout=60) as session:
                response: Response = await session.post(
                    url,
                    headers={
                        'User-Agent': self.faker.user_agent(),
                    },
                    data={
                        'email': email,
                        'password': password,
                    }
                )
                data = response.json()

            if data.get('data').get('token'):
                return data.get('data').get('token')

            return None

        except Exception as e:
            logger.error(f"Login Failed, error: {e}")
            return None


    async def get_token_from_mongo(self,email,password):

        existing = await self.collection.find_one({"email": email})

        if existing:
            logger.info(f"Token obtained from db")
            token = existing.get("token")

            return token

        else:
            logger.info(f'token does not exist in db')
            token = await self.get_login_session(email,password)

            data = {
                'email': email,
                'password': password,
                'token': token,
                'created_at': datetime.utcnow()
            }

            result = await self.collection.insert_one(data)
            logger.success(f"✅ Token successfully saved in db with ID: {result.inserted_id}")

            return token


    async def update_token(self,new_token: str, email:str):

        """
        Update access_jwt berdasarkan username.
        Jika username tidak ditemukan -> return pesan tidak ditemukan.
        Jika berhasil -> return data terbaru.
        """
        result = await self.collection.update_one(
            {"email": email},  # filter dokumen
            {
                "$set": {
                    "token": new_token,
                    "updated_at": datetime.utcnow()
                }
            }
        )

        if result.matched_count == 0:
            return {"status": "not_found", "message": f"email '{email}' tidak ditemukan."}

        # ambil data terbaru
        updated_doc = self.collection.find_one({"email": email}, {"_id": 0})
        return {"status": "success update token", "data": updated_doc}

