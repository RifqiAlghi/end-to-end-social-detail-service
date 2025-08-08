import pika 
import yaml

class RabbitMQ:
    def __init__(self, config_path='rabbitmq.yaml'):
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        rabbit_config = config['RabbitMQ']
        
        credential = pika.PlainCredentials(rabbit_config['User'], rabbit_config['Password'])
        parameter = pika.ConnectionParameters(
            host=rabbit_config['Host'],
            port=rabbit_config['Port'],
            virtual_host=rabbit_config['VHost'],
            credentials=credential
        )
        
        self.connection = pika.BlockingConnection(parameter)
        self.channel = self.connection.channel()
        
    def queue_name(self, queue_name):
        self.channel.queue_declare(queue=queue_name)
        
    def send(self, exchange, routing_key, message):
        self.channel.basic_publish(exchange=exchange, routing_key=routing_key, body=message)
        print(f"📩 Pesan dikirim: {message}")
        
    def close(self):
        self.connection.close()