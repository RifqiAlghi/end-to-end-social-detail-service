import srsly

from datetime import datetime

from helpers.tiktok.get_post_id import get_post_id
from library.tiktok.tiktok_service import get_data
from helpers.tiktok.mapper import Mapper
from helpers.tiktok.mapper import MappingError
from helpers.redis_cache import RedisCache
from controllers import Controllers
from helpers.output.driver.nsq import NsqOutputDriver


class GetDetail(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.map = Mapper()
        self.cache = RedisCache(
            host="192.168.20.175",
            db=9
        )
        self.data_output = NsqOutputDriver(
            topic="sc_tiktok_test",
            nsqd_http_address="http://192.168.20.33:4151"
        )

    async def handler(self,job: dict):
        url = job.get("url")
        hash_url = self.hash_url(url)

        # =============================
        # CACHE CHECK (READ)
        # =============================
        cache_key = f"crawl_detail:cache:tiktok:{hash_url}"
        if self.cache.exists(cache_key):
            self.log.warning(f"url already visited : {url}")
            return

        # =============================
        # CRAWLER
        # =============================
        try:
            post_id = get_post_id(url)
            crawling_at = int(datetime.now().timestamp())
            item = await get_data(post_id)

            self.log.success(f"SUCCESS CRAWLING")
            self.output.put({
                "id_post": hash_url,
                "platform": "tiktok",
                "state": "success_crawling"
            })

        except Exception as e:
            self.log.error(f"FAILED CRAWLING {url} | {e}")
            self.output.put({
                "id_post": hash_url,
                "platform": "tiktok",
                "state": "failed_crawling",
                "message":str(e)
            })
            raise

        # ==========================
        # MAPPING
        # ==========================
        try:
            aweme_detail = item.get("aweme_detail")
            if not aweme_detail:
                raise MappingError("aweme_detail missing")

            result = self.map.mapper(aweme_detail, job)

            self.log.success(f"SUCCESS MAPPING")
            self.output.put({
                "id_post": hash_url,
                "platform": "tiktok",
                "state": "success_mapping"
            })

        except MappingError as e:
            self.log.error(f"FAILED MAPPING {url} | {e}")
            self.output.put({
                "id_post": hash_url,
                "platform": "tiktok",
                "state": "failed_mapping",
                "message":str(e)
            })
            raise

        # ==========================
        # SEND TO NSQ
        # ==========================
        data = {"type": "feed", "data": result, "crawling_at": crawling_at}
        try:
            self.data_output.put(srsly.json_dumps(data))
            self.log.success(f"SUCCESS SEND TO NSQ")
            self.output.put({
                "id_post": hash_url,
                "platform": "tiktok",
                "state": "success_send_to_nsq"
            })
        except Exception as e:
            self.log.error(f"FAILED SEND TO NSQ {url} | {e}")
            self.output.put({
                "id_post": hash_url,
                "platform": "tiktok",
                "state": "failed_send_to_nsq",
                "message": str(e)
            })
            raise

        # =============================
        # CACHE SET (SUCCESS ONLY)
        # =============================
        self.cache.lock(cache_key, ttl=86400)

if __name__ == "__main__":
    gd = GetDetail(
        input = "tiktok_detail_test",
        source="beanstalk",
        beanstalk_host="10.11.121.100",
        beanstalk_port="11303",

        # OUTPUT (REDIS)
        destination="redis",
        output="crawl_state",
        redis_host="192.168.20.175",
        redis_port=6379,
        redis_db=9,
        redis_key_prefix="crawl_detail:state",
        )
    import asyncio
    asyncio.run(gd.main())