import requests
from datetime import datetime


class MessageBot:
    def __init__(self):
        pass
    
    def send_notif(self, source, id_topic, message,  s3 , category , kafka = '' ):
        try:
            headers = {
                'Accept': 'application/json, text/plain, */*',
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
                'content-type': 'application/x-www-form-urlencoded',
            }
            
            query = {
                'source' : source,
                'id_topic' : id_topic,
                'status_crawl' : 'Success',
                'message' : message,
                'pic' : 'Chahya_ris',
                'kafka' : kafka,
                's3' : s3,
                'crawling_time' : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'category' : category
            }
            
            response = requests.post('http://10.11.121.101:30046/api/v1/send_message/send_bot_message', params=query, headers=headers)
            response.raise_for_status()
            if response.status_code == 200:
                res_json = response.json()
                return res_json
        
        except Exception as e:
            try:
                error_query = {
                    'source': source,
                    'id_topic': id_topic,
                    'status_crawl': 'Failed',
                    'message': str(f'Failed to send data : {e}'),
                    'pic': 'Chahya_ris',
                    'kafka': kafka,
                    's3': s3,
                    'crawling_time' : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'category' : category
                }

                requests.post(
                    'http://10.11.121.101:30046/api/v1/send_message/send_bot_message',
                    params=error_query,
                    headers=headers
                )

            except Exception as inner_e:
                print(f"Gagal kirim error ke API: {inner_e}")

            print(f"Error saat mengirim notifikasi: {e}")

