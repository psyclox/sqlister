import requests
import random
import time
from fake_useragent import UserAgent
from lib.utils.logger import logger
from lib.core.settings import DEFAULT_TIMEOUT, DEFAULT_RETRIES, DEFAULT_USER_AGENT

class RequestManager:
    def __init__(self, url, headers=None, cookie=None, data=None, proxy=None, timeout=DEFAULT_TIMEOUT, retries=DEFAULT_RETRIES, agent=None):
        self.url = url
        self.headers = headers if headers else {}
        self.cookie = cookie
        self.data = data
        self.proxy = {"http": proxy, "https": proxy} if proxy else None
        self.timeout = timeout
        self.retries = retries
        self.ua = UserAgent()
        
        # Set User-Agent
        if agent:
            self.headers["User-Agent"] = agent
        elif "User-Agent" not in self.headers:
             self.headers["User-Agent"] = self.ua.random

        # Set Cookie
        if self.cookie:
            self.headers["Cookie"] = self.cookie

    def send(self, url=None, method="GET", data=None, params=None):
        target_url = url if url else self.url
        
        for attempt in range(self.retries + 1):
            try:
                if method == "POST" or self.data or data:
                    response = requests.post(
                        target_url,
                        data=data if data else self.data,
                        headers=self.headers,
                        proxies=self.proxy,
                        timeout=self.timeout,
                        verify=False
                    )
                else:
                    response = requests.get(
                        target_url,
                        params=params,
                        headers=self.headers,
                        proxies=self.proxy,
                        timeout=self.timeout,
                        verify=False
                    )
                
                return response
                
            except requests.exceptions.Timeout:
                logger.warning(f"Connection timeout (Attempt {attempt+1}/{self.retries})")
                if attempt == self.retries:
                    logger.error("Max retries exceeded. Target might be down or WAF block.")
                    return None
            except requests.exceptions.RequestException as e:
                logger.error(f"Connection error: {str(e)}")
                return None
            
            time.sleep(random.uniform(0.5, 1.5)) # Basic evasion
        
        return None
