"""
Base class for job data collectors
"""
from abc import ABC, abstractmethod
import time
import requests
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BaseJobCollector(ABC):
    """Base class for all job platform collectors"""
    
    def __init__(self, config):
        self.config = config
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random
        })
    
    @abstractmethod
    def search_jobs(self, role, location, max_results=50):
        """
        Search for jobs on the platform
        Returns: List of job dictionaries
        """
        pass
    
    def make_request(self, url, params=None, retries=3):
        """Make HTTP request with retry logic"""
        for attempt in range(retries):
            try:
                time.sleep(self.config.get('delay', 2))
                response = self.session.get(
                    url,
                    params=params,
                    timeout=self.config.get('timeout', 30)
                )
                response.raise_for_status()
                return response
            except Exception as e:
                logger.warning(f"Request failed (attempt {attempt + 1}/{retries}): {e}")
                if attempt == retries - 1:
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
        return None
    
    def parse_job_data(self, job_element):
        """Parse job data from HTML element (to be overridden)"""
        return {
            'title': '',
            'company': '',
            'location': '',
            'salary': '',
            'description': '',
            'skills': [],
            'posted_date': '',
            'url': ''
        }

