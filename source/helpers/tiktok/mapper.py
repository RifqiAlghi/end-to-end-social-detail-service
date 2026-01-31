import re
from library.tiktok.rapidapi_service import RapidAPIService
from library.tiktok.tiktok_mobile_mapping import TiktokMobileMapping


class MappingError(Exception):
    pass


class Mapper(RapidAPIService):
    def mapper(self, item, job):
        try:
            # =============================
            # VALIDATION AWAL
            # =============================
            if not item or "author" not in item:
                raise MappingError("Missing author in aweme_detail")

            account_id = item["author"].get("uid")
            if not account_id:
                raise MappingError("Missing author.uid")

            # =============================
            # PROFILE ENRICHMENT
            # =============================
            profile_author_stats = {
                "follower_count": 0,
                "following_count": 0,
                "digg_count": 0,
                "total_favorited": 0,
                "aweme_count": 0,
            }

            author_stats = {}

            profile_detail = self.account_info_tiktok(account_id=account_id)

            if profile_detail and profile_detail.get("user"):
                author_stats = profile_detail["user"]

                item["author"].update(author_stats)

                profile_author_stats = {
                    "follower_count": author_stats.get("followerCount", 0),
                    "following_count": author_stats.get("followingCount", 0),
                    "digg_count": author_stats.get("diggCount", 0),
                    "total_favorited": author_stats.get("heartCount", 0),
                    "aweme_count": author_stats.get("videoCount", 0),
                }

            item["author"].update(profile_author_stats)

            # =============================
            # CORE MAPPING
            # =============================
            mapper = TiktokMobileMapping()

            post = mapper.new_mapping(post=item)
            if not post:
                raise MappingError("new_mapping returned empty result")

            post = mapper.mapping_post(post=post)
            if not post:
                raise MappingError("mapping_post returned empty result")

            # =============================
            # POST PROCESSING
            # =============================
            post["source_from"] = "keywordfeedrapidapi"
            post["search_metadata"] = job
            post["_metadata"] = job.get("metadata", {})
            post["media_tags"] = job.get("media_tags", [])

            hashtags = re.findall(
                r"#(\w+)",
                post.get("post_desc", "") or ""
            )
            post["hashtags"] = hashtags
            post["author_stats"] = profile_author_stats

            return post

        except MappingError:
            # lempar ulang biar controller tahu ini MAPPING error
            raise

        except Exception as e:
            # bungkus error lain sebagai MappingError
            raise MappingError(str(e))
