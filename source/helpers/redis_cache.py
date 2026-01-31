import redis


class RedisCache:
    def __init__(self, host="localhost", port=6379, db=0, password=None):
        self.redis = redis.Redis(
            host=host,
            port=port,
            db=db,
            password=password,
            decode_responses=True,
        )

    def exists(self, key: str) -> bool:
        return self.redis.exists(key) == 1

    def lock(self, key: str, ttl: int) -> bool:
        """
        SET key NX EX ttl
        return True  -> key berhasil diset
        return False -> key sudah ada
        """
        return self.redis.set(name=key, value=1, nx=True, ex=ttl)
