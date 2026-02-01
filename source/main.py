import argparse
import asyncio

if __name__ == "__main__":
    argp = argparse.ArgumentParser()
    argp.add_argument("-c", "--config", dest="config", type=str, default="config.ini")

    argp_sub = argp.add_subparsers(title="action", help="-h / --help to see usage")

    argp_crawler = argp_sub.add_parser("crawler")
    argp_crawler.set_defaults(which="crawler")
    argp_crawler.add_argument("--mode", dest="mode", type=str)
    argp_crawler.add_argument("--type", dest="type", type=str)
    

    args = argp.parse_args()
    
    if args.which == "crawler":
        if args.mode == "detail":
            if args.type == 'tiktok':
                from controllers.tiktok.get_post_detail import GetDetail
                c = GetDetail(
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
                asyncio.run(c.main())

