import argparse
import asyncio

if __name__ == "__main__":
    argp = argparse.ArgumentParser()
    argp.add_argument("-c", "--config", dest="config", type=str, default="config.ini")
    argp.add_argument("-s", "--source", dest="source", type=str)
    argp.add_argument("-d", "--destination", dest="destination", type=str)
    argp.add_argument("-i", "--input", dest="input", type=str)
    argp.add_argument("-o", "--output", dest="output", type=str)
    
    argp.add_argument("--beanstalk-host", dest="beanstalk_host", type=str)
    argp.add_argument("--beanstalk-port", dest="beanstalk_port", type=int)
    argp.add_argument("--bootstrap-servers", dest="bootstrap_servers", type=str)
    argp.add_argument("--nsqd-http-address", dest="nsqd_http_address", type=str)
    argp.add_argument("--rabbit-host", dest="rabbit_host", type=str)
    argp.add_argument("--rabbit-port", dest="rabbit_port", type=str)
    argp.add_argument("--rabbit-username", dest="rabbit_username", type=str)
    argp.add_argument("--rabbit-password", dest="rabbit_password", type=str)
    argp.add_argument("--rabbit-virtual-host", dest="rabbit_virtual_host", type=str)
    argp.add_argument("--rabbit-exchange", dest="exchange", type=str)
    argp.add_argument("--rabbit-routing-keys", dest="routing_keys", type=str)


    argp_sub = argp.add_subparsers(title="action", help="-h / --help to see usage")

    argp_crawler = argp_sub.add_parser("crawler")
    argp_crawler.set_defaults(which="crawler")
    argp_crawler.add_argument("--mode", dest="mode", type=str)
    argp_crawler.add_argument("--type", dest="type", type=str)
    

    args = argp.parse_args()
    
    if args.which == "crawler":   
        if args.mode == "map":
            from controllers.map.crawling import MapCrawling
            c = MapCrawling(**args.__dict__)
            asyncio.run(c.main())
        
        
        
            
        if args.mode == "visual":
            from controllers.visual.crawling import Visual
            c = Visual(**args.__dict__)
            asyncio.run(c.main())
        
        if args.mode == "groperti":
            from controllers.groperti.crawling import Groperti
            c = Groperti(**args.__dict__)
            asyncio.run(c.main())
        
        if args.mode == "cariproperti":
            from controllers.cariproperti.crawling import CariProperti
            c = CariProperti(**args.__dict__)
            asyncio.run(c.main())
            
        if args.mode == "komoditi":
            from controllers.komoditi.crawling import Komoditi
            c = Komoditi(**args.__dict__)
            asyncio.run(c.main())
        
        if args.mode == "smesco":
            if args.type == "pusher":
                from controllers.smesco.crawling import Smesco
                c = Smesco(**args.__dict__)
                asyncio.run(c.pusher())
            
            if args.type == "handler":
                from controllers.smesco.crawling import Smesco
                c = Smesco(**args.__dict__)
                asyncio.run(c.main())