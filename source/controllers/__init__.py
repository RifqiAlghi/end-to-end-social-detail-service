import random
import time
import redis
import asyncio
import json

from rabbitmq.rabbitmq import RabbitMQ
from urllib.parse import urlparse
from faker import Faker
from httpx import AsyncClient, Response
from loguru import logger
from stem.control import Controller
from stem import Signal
from abc import ABC
from configparser import ConfigParser
from helpers.input import Input
from helpers.output import Output
from helpers.metadata import Metadata
from library.disphub_service import DisphubService
from library.token_management import TokenManagement

class Controllers(ABC):

    job: dict = {}

    def __init__(self, *args, **kwargs):
        self.config = ConfigParser()
        self.config.read(kwargs.get("config","config.ini"))
        self.log = logger
        self.ip_proxy = [
            "http://CDGpCViqj0EYiSQ1:iVb8XldT3hy0QfzO@geo.iproyal.com:12321"
        ]
        self.faker = Faker()
        if kwargs.get("source"):
            self.input_name = kwargs.get("input")
            self.source_name = kwargs.get("source")
            self.input = Input(*args, **kwargs)
        else:
            self.input = None
        if kwargs.get("destination"):
            self.output_name = kwargs.get("output")
            self.destination_name = kwargs.get("destination")
            self.output = Output(*args, **kwargs)
        self.ssdb = redis.StrictRedis(
            host=kwargs.get("ssdb_host"),
            port=kwargs.get("ssdb_port"),
            password=kwargs.get("ssdb_password"),
            max_connections=500,
        )
        self.email = 'admin@example.com'
        self.password = 'boO#AqJf4NGFxhdQ0hME'
        self.base_url = "https://sipdhub.kemendagri.go.id"
        self.disphub_service = DisphubService()
        self.token = TokenManagement()
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()


    async def handler(self, job: dict):
        pass


    async def get_proxy_webshare(self):
        session: AsyncClient = AsyncClient()
        response: Response = await session.request(
            "GET",
            url="https://proxy.webshare.io/api/v2/proxy/list/",
            timeout=60,
            headers={
                "Authorization": "Token ajpn9foazbf4yep24bacq4ulobbqgsvzhofaztqz",
            },
            params={
                "mode": "direct",
                "page": "1",
                "page_size": "25",
            },
        )
        
        proxy_list = response.json()["results"]
        proxy_url = random.choices(proxy_list)[0]
        proxy_url = f"http://{proxy_url['username']}:{proxy_url['password']}@{proxy_url['proxy_address']}:{proxy_url['port']}"
        proxies = {
            "http://": proxy_url,
            "https://": proxy_url,
        }
        self.log.info(f"using proxy: {proxies}")

        return proxies

    def get_proxy(self):
        proxy_url = random.choices(self.ip_proxy)[0]
        proxies = {
            "http://": proxy_url,
            "https://": proxy_url,
        }
        self.log.info(f"using proxy: {proxies}")

        return proxies

    def __change_ip(self, password):
        controller: Controller = Controller.from_port(
            address=self.IP_SERVICE_TOR, port=32091
        )
        controller.authenticate(password=password)
        controller.signal(Signal.NEWNYM)
        for i in range(round(controller.get_newnym_wait()), 0, -1):
            self.log.info(f"waiting change ip {i:>2d} s")
            time.sleep(1)
        self.log.success("success change ip")
        time.sleep(2)

    @staticmethod
    def async_retry(delay: int = 60, exceptions=(Exception,)):
        from functools import wraps

        """
        Decorator untuk retry fungsi async tanpa batas.

        Dipakai di file lain:
            from controllers import Controllers

            class DisphubService:
                @Controllers.async_retry(delay=20)
                async def get_ssro(...):
                    ...
        """

        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                attempt = 0
                while True:
                    attempt += 1
                    try:
                        return await func(*args, **kwargs)
                    except exceptions as e:
                        print(f"[retry] {func.__name__} percobaan ke-{attempt} gagal: {e!r}")
                        print(f"[retry] coba lagi dalam {delay} detik...\n")
                        await asyncio.sleep(delay)

            return wrapper

        return decorator

    async def meta_data(
            self,link,
            s3_path,
            file_size,
            file_name,
            range_data,
            title,
            category,
            subtitle=None):
            domain = urlparse(link).netloc

            metadata = self.metadata.generate(
                link=link,
                tags=[domain, 'statistik', 'kementerian'],
                source=domain,
                title=title,
                sub_title=subtitle,
                category=category,
                range_data=range_data,
                path_data=s3_path,
                path=[s3_path],
                region='Indonesia',
                level='Nasional',
                schedule_interval='yearly',
                crawl_method='Api',
                content_type=['json'],
                file_size=file_size
            )

            # os.makedirs(f"metadata/", exist_ok=True)
            # with open(f"metadata/{file_name}.json", "w", encoding="utf-8") as f:
            #     json.dump(metadata, f, indent=2, ensure_ascii=False)

            # file_size = os.path.getsize(s3_path)

            message = json.dumps(metadata)
            self.rabbit.send('portal.request', 'portal.request.se', message)
            self.log.success(f"success send metadata to rabbitmq {file_name}")