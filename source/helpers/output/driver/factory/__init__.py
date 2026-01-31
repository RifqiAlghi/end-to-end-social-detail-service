from exception.exception import OutputDriverNotRecognizeException
from helpers.output.driver.file import FileOutputDriver
from helpers.output.driver.nsq import NsqOutputDriver
from helpers.output.driver.beanstalk import BeanstalkOutputDriver
from helpers.output.driver.kafka import KafkaOutputDriver
from helpers.output.driver.std import StdOutputDriver
from helpers.output.driver.rabbitmq import RabbitMQOutputDriver
from helpers.output.driver.redis import RedisOutputDriver



class OutputDriverFactory:
    @staticmethod
    def create_output_driver(*args, **kwargs):
        destination = kwargs.get("destination")
        assert destination, "Destination is required"
        if destination == "nsq":
            return OutputDriverFactory.create_nsq_output_driver(*args, **kwargs)
        elif destination == "beanstalk":
            return OutputDriverFactory.create_beanstalk_output_driver(*args, **kwargs)
        elif destination == "kafka":
            return OutputDriverFactory.create_kafka_output_driver(*args, **kwargs)
        elif destination == "file":
            return OutputDriverFactory.create_file_output_driver(*args, **kwargs)
        elif destination == "rabbit":
            return OutputDriverFactory.create_rabbit_output_driver(*args, **kwargs)
        elif destination == "redis":
            return OutputDriverFactory.create_redis_output_driver(*args, **kwargs)
        else:
            raise OutputDriverNotRecognizeException()

    @staticmethod
    def create_std_output_driver(*args, **kwargs):
        return StdOutputDriver(*args, **kwargs)

    @staticmethod
    def create_nsq_output_driver(*args, **kwargs):
        return NsqOutputDriver(
            topic=kwargs.pop("output"),
            nsqd_http_address=kwargs.pop("nsqd_http_address"),
            *args,
            **kwargs
        )

    @staticmethod
    def create_beanstalk_output_driver(*args, **kwargs):
        return BeanstalkOutputDriver(
            tube=kwargs.pop("output"),
            host=kwargs.pop("beanstalk_host"),
            port=kwargs.pop("beanstalk_port"),
            *args,
            **kwargs
        )

    @staticmethod
    def create_rabbit_output_driver(*args, **kwargs):
        
        return RabbitMQOutputDriver(
            host=kwargs.pop("rabbit_host") or '192.168.20.104',
            port=kwargs.pop("rabbit_port") or '5672',
            username=kwargs.pop("rabbit_username") or 'dev',
            password=kwargs.pop("rabbit_password") or 'rahasia2020',
            virtual_host=kwargs.pop("rabbit_virtual_host") or '/dev',
            exchange=kwargs.pop("exchange"),
            routing_keys=kwargs.pop("routing_keys"),
            *args,
            **kwargs
        )

    @staticmethod
    def create_kafka_output_driver(*args, **kwargs):
        return KafkaOutputDriver(
            topic=kwargs.pop("output"),
            bootstrap_servers=kwargs.pop("bootstrap_servers").split(","),
            *args,
            **kwargs
        )

    @staticmethod
    def create_file_output_driver(*args, **kwargs):
        return FileOutputDriver(kwargs.pop("output"), *args, **kwargs)

    @staticmethod
    def create_redis_output_driver(*args, **kwargs):
        return RedisOutputDriver(
            host=kwargs.pop("redis_host"),
            port=kwargs.pop("redis_port", 6379),
            db=kwargs.pop("redis_db", 0),
            password=kwargs.pop("redis_password", None),
            key_prefix=kwargs.pop("redis_key_prefix", "crawl"),
            *args,
            **kwargs
        )