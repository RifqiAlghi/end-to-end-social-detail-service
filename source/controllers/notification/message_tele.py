import requests

class MessageTele:
    def __init__(self):
        self.url = "https://api.telegram.org/bot"
        self.token = "8127281494:AAHJHvhGiRVH8HCmDslkn0or9GtdeDWyhW0"
        self.chat_id = "1312442009"
        
    
    def send_message(self, message):
        BOT_TOKEN = self.token
        try:
            response = requests.post('https://api.telegram.org/bot%s/sendMessage' % BOT_TOKEN,
            json={
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown"
            })
            
            return response
            
        except Exception as e:
            print(f'Message tidak terkirim',e)