import atexit
from loguru import logger
from time import sleep
from greenstalk import Client, TimedOutError, Job

class ConnectionBeanstalk:
    def __init__(self, host: str, port: str, tube: str) -> None:
        self.client = None
        retrys = 5
        
        for i in range(retrys):
            try:
                self.client = Client((host, port), use=tube, watch=tube)
                atexit.register(self.close)  # Only register after successful connection
                break
            except OSError as e:
                if e.errno == 24:  # Too many open files
                    logger.error(f"Attempt {i+1}/{retrys}: Error: {e}. Waiting before retry...")
                    # Don't try to close if client wasn't created
                    if self.client is not None:
                        self.close()
                    sleep(5)
                else:
                    raise
        
        if self.client is None:
            raise ConnectionError(f"Failed to connect after {retrys} attempts")

    def close(self) -> None:
        if self.client is not None:
            try:
                self.client.close()
            except Exception as e:
                logger.error(f"Error while closing connection: {e}")
            finally:
                self.client = None