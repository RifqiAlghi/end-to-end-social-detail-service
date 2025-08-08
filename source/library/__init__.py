import logging
import requests

from enum import Enum
from pydantic import BaseModel, HttpUrl
from typing import Optional, Union
from datetime import datetime
from urllib.parse import urljoin


logger = logging.getLogger(__name__)

class Producer:
    def __init__(self, nsqd_http_address):
        self.nsqd_http_address = nsqd_http_address
        self.session = requests.session()

    def publish(self, message, topic, defer=10000):
        request = requests.PreparedRequest()
        request.prepare_url(urljoin(self.nsqd_http_address, 'pub'), params=dict(topic=topic, defer=defer))
        self.session.post(request.url, message)


class CrawlTaskStatusEnum(str, Enum):
    registered = "registered"
    new = "new"
    ready = "ready"
    stored = "stored"
    extracted = "extracted"
    completed = "completed"
    failed_fetcher = "failed-fetch"
    failed_extracted = "failed-extract"
    


class  CrawlTask(BaseModel):
    id: str
    domain_id: str
    status: CrawlTaskStatusEnum
    referrer_url: Optional[Union[HttpUrl,str]] = None
    url: Union[HttpUrl,str]
    domain: str
    depth: Optional[int] = None
    access_type: Optional[str] = None
    priority: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    reason: Optional[str] = None
    content_type: Optional[str] = None