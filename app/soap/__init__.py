from asyncio import sleep
from os import stat
from time import sleep

import httpx
import xmltodict

from .request_builder import SoapRequiestBuilder
from .request_queue import RequestQueue
from .response_parser import SoapResponseParser

response_parser = SoapResponseParser()
request_builder = SoapRequiestBuilder()
request_queue = RequestQueue()
