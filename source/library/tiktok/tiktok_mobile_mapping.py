import json
from datetime import datetime

import jmespath


class TiktokMobileMapping:
    def mapping_post(self, post):
        try:
            account_details = post["author"]
            username = account_details["uniqueId"]
            user_id = account_details["id"]
            sec_uid = account_details["secUid"]

            post_id = post["id"]
            post_desc = post["desc"]
            createtime = post["createTime"]
            post_date = datetime.utcfromtimestamp(int(createtime))
            post_date = post_date.strftime("%Y-%m-%d %H:%M:%S")

            post_details = post["video"]
            post_stats = post["stats"]
            post_like = post_stats["diggCount"]
            post_comment = post_stats["commentCount"]

            try:
                post_hashtags = post["textExtra"]
                hashtags = []
                for tags in post_hashtags:
                    tags = tags["hashtagName"]
                    if tags:
                        hashtags.append(tags)
            except:
                hashtags = []

            post_link = "https://www.tiktok.com/@{}/video/{}?lang=en".format(
                username, post_id
            )

            crawling_date = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            crawling_at = int(datetime.now().timestamp())

            data = {
                "raw_data": post,
                "username": username,
                "crawling_date": crawling_date,
                "crawling_at": crawling_at,
                "_timestamp": createtime,
                "user_id": user_id,
                "sec_uid": sec_uid,
                "post_id": post_id,
                "post_desc": post_desc,
                "post_like": post_like,
                "post_comment": post_comment,
                "post_date": post_date,
                "post_createtime": createtime,
                "hashtags": hashtags,
                "link": post_link,
            }
            return data
        except Exception as e:
            raise e

    def new_mapping(self, post):
        challanges = []
        try:
            for challange in post["cha_list"]:
                challanges.append(
                    dict(
                        id=challange["cid"],
                        title=challange["cha_name"],
                        desc=challange["desc"],
                        profileThumb="",
                        profileMedium="",
                        profileLarger="",
                        coverThumb="",
                        coverMedium="",
                        coverLarger="",
                        isCommerce=challange["is_commerce"],
                    )
                )
        except:
            challanges = []

        textExtra = []
        try:
            for textextra in post["text_extra"]:
                user_id = ""
                if "user_id" in textextra:
                    user_id = textextra["user_id"]
                is_commerce = ""
                if "is_commerce" in textextra:
                    is_commerce = textextra["is_commerce"]
                hashtag_name = ""
                if "hashtag_name" in textextra:
                    hashtag_name = textextra["hashtag_name"]
                hashtag_id = ""
                if "hashtag_id" in textextra:
                    hashtag_id = textextra["hashtag_id"]
                textExtra.append(
                    dict(
                        awemeId="",
                        start=textextra["start"],
                        end=textextra["end"],
                        hashtagName=hashtag_name,
                        hashtagId=hashtag_id,
                        type=textextra["type"],
                        userId=user_id,
                        isCommerce=is_commerce,
                        userUniqueId="",
                        secUid=textextra["sec_uid"],
                        subType="",
                    )
                )
        except:
            textExtra = []

        try:
            downloadAddr = post["video"]["download_addr"]["url_list"]
        except:
            downloadAddr = ""

        try:
            bit_rate = post["video"]["bit_rate"][0]["bit_rate"]
        except:
            bit_rate = ""

        data = dict(
            id=jmespath.search("video_id||aweme_id", post),
            desc=jmespath.search("desc||title", post),
            createTime=post["create_time"],
            video=dict(
                id=jmespath.search("video_id||aweme_id", post),
                height=jmespath.search("video.height||height", post),
                width=jmespath.search("video.width||width", post),
                duration=jmespath.search("video.duration||duration", post),
                ratio=jmespath.search("video.ratio||ratio", post),
                cover=jmespath.search("video.cover.url_list[0]||cover", post),
                originCover=jmespath.search(
                    "video.origin_cover.url_list[0]||origin_cover", post
                ),
                dynamicCover=jmespath.search(
                    "video.dynamic_cover.url_list[0]||ai_dynamic_cover", post
                ),
                playAddr=jmespath.search("video.play_addr.url_list[0]||play", post),
                downloadAddr=jmespath.search(
                    "video.download_addr.url_list[0]||wmplay||play", post
                ),
                shareCover=[
                    jmespath.search(
                        "video.origin_cover.url_list[0]||origin_cover", post
                    ),
                    jmespath.search(
                        "video.dynamic_cover.url_list[0]||ai_dynamic_cover", post
                    ),
                ],
                reflowCover=jmespath.search(
                    "video.dynamic_cover.url_list[0]||ai_dynamic_cover", post
                ),
                bitrate=bit_rate,
                encodedType="normal",
                format="mp4",
                videoQuality="normal",
                encodeUserTag="",
            ),
            author=dict(
                id=jmespath.search("author.uid||author.id", post),
                uniqueId=jmespath.search("author.unique_id||author.unique_id", post),
                nickname=jmespath.search("author.nickname||author.nickname", post),
                avatarThumb=jmespath.search(
                    "author.avatar_thumb.url_list[0]||author.avatarThumb",
                    post,
                ),
                avatarMedium=jmespath.search(
                    "author.avatar_medium.url_list[0]||author.avatarMedium",
                    post,
                ),
                avatarLarger=jmespath.search(
                    "author.avatar_larger.url_list[0]||author.avatar||author.avatarMedium",
                    post,
                ),
                signature=jmespath.search(
                    "author.signature",
                    post,
                ),
                verified=(
                    True
                    if post.get("author", {}).get("custom_verify")
                    == "Akun Terverifikasi"
                    else False
                ),
                secUid=jmespath.search(
                    "author.sec_uid||author.secUid",
                    post,
                ),
                secret=True if post.get("author", {}).get("secret") == 1 else False,
                ftc=False,
                relation=(
                    True if post.get("author", {}).get("friends_status") == 1 else False
                ),
                openFavorite=False,
                commentSetting=jmespath.search(
                    "author.comment_setting",
                    post,
                ),
                duetSetting=jmespath.search(
                    "interact_permission.duet",
                    post,
                ),
                stitchSetting=jmespath.search(
                    "interact_permission.stitch",
                    post,
                ),
                privateAccount=(
                    True
                    if post.get("author", {}).get("is_private_account") == 1
                    else False
                ),
                downloadSetting=0,
            ),
            music=dict(
                id=jmespath.search(
                    "music.id_str||music_info.id",
                    post,
                ),
                title=jmespath.search(
                    "music.title||music_info.title",
                    post,
                ),
                playUrl=jmespath.search(
                    "music.play_url.url_list[0]||music_info.play",
                    post,
                ),
                coverThumb=jmespath.search(
                    "music.cover_thumb.url_list[0]||music_info.cover",
                    post,
                ),
                coverMedium=jmespath.search(
                    "music.cover_thumb.url_list[0]||music_info.cover",
                    post,
                ),
                coverLarge=jmespath.search(
                    "music.cover_thumb.url_list[0]||music_info.cover",
                    post,
                ),
                authorName=jmespath.search(
                    "music.author||music_info.author",
                    post,
                ),
                original=jmespath.search(
                    "music.is_original||music_info.original",
                    post,
                ),
                duration=jmespath.search(
                    "music.duration||music_info.duration",
                    post,
                ),
                album=jmespath.search(
                    "music.album||music_info.album",
                    post,
                ),
            ),
            challanges=challanges,
            stats=dict(
                diggCount=jmespath.search(
                    "statistics.digg_count||digg_count",
                    post,
                ),
                shareCount=jmespath.search(
                    "statistics.share_count||share_count",
                    post,
                ),
                commentCount=jmespath.search(
                    "statistics.comment_count||comment_count",
                    post,
                ),
                playCount=jmespath.search(
                    "statistics.play_count||play_count",
                    post,
                ),
                collectCount=jmespath.search(
                    "statistics.collect_count||collect_count",
                    post,
                ),
                downloadCount=jmespath.search(
                    "statistics.download_count||download_count",
                    post,
                ),
                forward_Count=jmespath.search(
                    "statistics.forward_count||forward_count",
                    post,
                ),
                losecommentCount=jmespath.search(
                    "statistics.lose_comment_count||lose_comment_count",
                    post,
                ),
                loseCount=jmespath.search(
                    "statistics.lose_count||lose_count",
                    post,
                ),
                whatsappshareCount=jmespath.search(
                    "statistics.whatsapp_share_count||whatsapp_share_count",
                    post,
                ),
            ),
            duetInfo={"duetFromId": "0"},
            originalItem=False,
            officalItem=False,
            textExtra=textExtra,
            secret=True if post.get("author", {}).get("secret") == 1 else False,
            forFriend=False,
            digged=True if post.get("user_digged") == 1 else False,
            itemCommentStatus=post["item_comment_settings"],
            showNotPass=False,
            vl1=False,
            itemMute=False,
            authorStats=dict(
                diggCount=jmespath.search(
                    "author.digg_count||profile_author_stats_default.digg_count",
                    post,
                ),
                followerCount=jmespath.search(
                    "author.follower_count||profile_author_stats_default.followerCount",
                    post,
                ),
                followingCount=jmespath.search(
                    "author.following_count||profile_author_stats_default.followingCount",
                    post,
                ),
                heart=jmespath.search(
                    "author.total_favorited||profile_author_stats_default.heart",
                    post,
                ),
                heartCount=jmespath.search(
                    "author.total_favorited||profile_author_stats_default.heart",
                    post,
                ),
                videoCount=jmespath.search(
                    "author.aweme_count||profile_author_stats_default.videoCount",
                    post,
                ),
            ),
            privateItem=False,
            duetEnabled=(
                True if post.get("interact_permission", {}).get("duet") == 1 else False
            ),
            stitchEnabled=(
                True
                if post.get("interact_permission", {}).get("stitch") == 1
                else False
            ),
            shareEnabled=(
                False
                if jmespath.search(
                    "status.allow_share||profile_author_stats_default.videoCount",
                    post,
                )
                else True
            ),
            isAd=jmespath.search(
                "is_ads||is_ad",
                post,
            ),
            collected=False,
        )
        return data
