import json
from .connection import ConnectionBeanstalk, TimedOutError, Client, Job

from loguru import logger
from typing import Generator, Dict

class Beanstalk:
    def __init__(self, host: str, port: str, tube: str) -> None:
        self.connection: ConnectionBeanstalk = ConnectionBeanstalk(host, port, tube)
        self.job: Job = None
        ...
        
    def get(self) -> Generator[Dict[str, any], any, None]:
        while True:
            try:
                self.job = self.connection.client.reserve(timeout=10)
                yield json.loads(self.job.body)
                self.__delete()
            except TimedOutError:
                yield None
            except Exception as err:
                logger.info(f'GET ERROR :: MESSAGE [ {str(err)} ]')
            
    def put(self, output: str, **kwargs) -> None:
        try:
            self.connection.client.put(body=output, **kwargs)
        except Exception as err:
            logger.error(f'PUT ERROR :: MESSAGE [ {str(err)} ]')
        ...

    def __delete(self) -> None:
        try:
            if self.job:
                self.connection.client.delete(self.job)
                self.job = None
        except Exception as err:
            logger.error(f'DELETE ERROR :: MESSAGE [ {str(err)} ]')
        ...

    def __bury(self, **kwargs) -> None:
        try:
            if self.job:
                self.connection.client.bury(self.job, **kwargs)
                self.job = None
        except Exception as err:
            logger.error(f'BURY ERROR :: MESSAGE [ {str(err)} ]')
        ...

    def exception_handler(self, **kwargs) -> None:
        try:
            action = kwargs.get("action")
            if action == "delete":
                self.__delete()
            else:
                self.__bury()
        except Exception as err:
            logger.error(f'EXCEPTION ERROR :: MESSAGE [ {str(err)} ]')
            
    def close(self) -> None:
        self.connection.close()
