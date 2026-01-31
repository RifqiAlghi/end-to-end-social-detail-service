import atexit
import json
import time
import redis

from helpers.output.driver import OutputDriver


class RedisOutputDriver(OutputDriver):
    """
    Redis Output Driver
    Digunakan untuk:
    - logging hasil crawl
    - deduplication
    - state management (success / failed)
    """

    name = "redis"

    def __init__(
        self,
        host: str,
        port: int = 6379,
        db: int = 0,
        password: str | None = None,
        key_prefix: str = "crawl",
        *args,
        **kwargs
    ):
        super(RedisOutputDriver, self).__init__(*args, **kwargs)

        self.key_prefix = key_prefix
        self.redis = redis.StrictRedis(
            host=host,
            port=port,
            db=db,
            password=password,
            decode_responses=True,
            socket_timeout=10,
            socket_connect_timeout=10,
        )

        # test koneksi
        self.redis.ping()

        atexit.register(self.close)

    def _key(self, platform: str, id_: str):
        return f"{self.key_prefix}:{platform}:{id_}"

    def put(self, output: dict, **kwargs):
        """
        output contoh:
        {
            "id_post": "1234321",
            "platform": "tiktok",
            "state": "success"
        }
        """
        platform = output.get("platform")
        id_ = output.get("id_post")
        state = output.get("state", "unknown")
        message = output.get("message", None)

        if not platform or not id_:
            raise ValueError("platform dan id_post wajib ada")

        key = self._key(platform, id_)

        payload = {
            "id_post": id_,
            "platform": platform,
            "state": state,
            "message":message,
            "timestamp": int(time.time())
        }

        self.redis.set(key, json.dumps(payload))

    def close(self):
        try:
            self.redis.close()
        except Exception:
            pass
