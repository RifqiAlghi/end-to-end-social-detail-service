import atexit

import pika
from helpers.output.driver import OutputDriver


class RabbitMQOutputDriver(OutputDriver):
    name = "rabbitmq"

    def __init__(
        self,
        username: str =None,
        password: str =None,
        host: str =None,
        port: str =None,
        virtual_host: str = None,
        exchange: str = None,
        routing_keys: str =None,
        *args,
        **kwargs
    ):
        super(RabbitMQOutputDriver, self).__init__(*args, **kwargs)

        self.credential = pika.PlainCredentials(
            username=username,
            password=password
        )

        parameter = pika.ConnectionParameters(
            host=host,
            port=port,
            virtual_host=virtual_host,
            credentials=self.credential
        )

        connection = pika.BlockingConnection(parameter)
        self.channel = connection.channel()

        self.exchange = exchange
        self.routing_keys = routing_keys


    def put(self, output: str, **kwargs):
        self.channel.basic_publish(exchange=self.exchange,routing_key=self.routing_keys, body=output)

    def close(self):
        self.channel.close()
