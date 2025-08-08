from controllers import Controllers
from bs4 import BeautifulSoup
import cloudscraper
import re
import json
from helpers.metadata import Metadata
from s3 import S3
from rabbitmq.rabbitmq import RabbitMQ
from controllers.notification.message_bot import MessageBot
from urllib.parse import urlparse


class Visual(Controllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = "https://www.visualcapitalist.com/ranked-50-countries-that-can-feed-themselves/"
        self.scraper = cloudscraper.create_scraper()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
        }
        self.metadata = Metadata()
        self.rabbit = RabbitMQ()
        self.bot = MessageBot()
        
    def remove_emoji(self,text):
    
        return re.sub(r'[\U00010000-\U0010ffff]', '', text)
    
    def get_table(self):
        try:
            response = self.scraper.get(self.base_url, headers=self.headers).text
            soup = BeautifulSoup(response, "html.parser")
            
            title = soup.select_one('h1.mvp-post-title.left.entry-title').text
            
            content = soup.select_one('#mvp-content-main')


            paragraphs_el = content.select('p')
            list_paragraph = paragraphs_el[3:-1]

            paragraph = ' '.join([el.get_text(" ", strip=True) for el in list_paragraph])
            
            percent_el = content.select('ul li')
            list_percent = percent_el[6:]
            percent = ' '.join([el.get_text(" ", strip=True) for el in list_percent])
            
            
            table_1 = soup.select_one('#tablepress-5928')
            table_2 = soup.select_one('#tablepress-5929')
            
            keys_1 = [el.get_text(" ", strip=True).lower().replace(" ", "_") for el in table_1.select("thead tr th")]


            rows_1 = table_1.select("tbody tr")


            data_1 = []
            for i, row in enumerate(rows_1, start=1):
                values = [self.remove_emoji(el.get_text(strip=True)) for el in row.select("td")]
                item = dict(zip(keys_1, values))
                item["rank"] = i  
                data_1.append(item)
                
            
            keys_2 = [el.get_text(" ", strip=True).lower().replace(" ", "_") for el in table_2.select("thead tr th")]


            rows_2 = table_2.select("tbody tr")

            data_2 = []
            for row in rows_2:
                values = [self.remove_emoji(el.get_text(strip=True)) for el in row.select("td")]
                data_2.append(dict(zip(keys_2, values)))
                
            return {
                "title": title,
                "article": paragraph + percent,
                "table": data_1,
                
            }
            
        except Exception as err:
            self.log.error(f"Error occurred: {str(err)}")
            return None
        
    
    async def main(self):
        data = self.get_table()
        
        domain = urlparse(self.base_url).netloc
        
        s3_path = f's3://datalake/data/statistics/visualcapitalist/50_most_food.json'
        
        metadata = self.metadata.generate(
                link= self.base_url,
                tags=[domain, 'statistik', 'swasta'],
                source=domain,
                title=data['title'],
                description=data['article'],
                category="economy",
                path_data = s3_path,
                path = [s3_path],
                region = 'global',
                level = 'international',
                schedule_interval = 'one_time',
                crawl_method = 'HTML Scraping',
                content_type = ['json']
            )
        
        S3.upload_json(s3_path.replace("s3://datalake/", ""), data)
        self.log.success(f"success upload to s3 {s3_path}")
        
        message = json.dumps(metadata)
        self.rabbit.send('portal.request', 'portal.request.se', message)
        self.log.success(f"success send metadata to rabbitmq {data['title']}")
        
        message_bot = f'Success send to S3 and send to rabbitmq '
            
        self.bot.send_notif(metadata['source'], 4888, message_bot, s3_path, "economy")
        
        with open("metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)
        self.log.success("success metadata")
        
        with open("50_most_food.json", "w") as f:
            json.dump(data, f, indent=2)
        self.log.success("success")