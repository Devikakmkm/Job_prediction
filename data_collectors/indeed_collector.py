"""
Indeed job data collector
"""
from data_collectors.base_collector import BaseJobCollector
from bs4 import BeautifulSoup
import re
import logging

logger = logging.getLogger(__name__)

class IndeedCollector(BaseJobCollector):
    """Collector for Indeed job postings"""
    
    def search_jobs(self, role, location, max_results=50):
        """Search Indeed jobs"""
        jobs = []
        
        try:
            base_url = "https://www.indeed.com/jobs"
            params = {
                'q': role,
                'l': location,
                'start': 0
            }
            
            response = self.make_request(base_url, params=params)
            
            if response:
                soup = BeautifulSoup(response.content, 'html.parser')
                job_cards = soup.find_all('div', class_='job_seen_beacon')
                
                for card in job_cards[:max_results]:
                    try:
                        job_data = self.parse_indeed_job(card)
                        if job_data:
                            jobs.append(job_data)
                    except Exception as e:
                        logger.error(f"Error parsing Indeed job: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error searching Indeed jobs: {e}")
        
        return jobs
    
    def parse_indeed_job(self, card):
        """Parse Indeed job card"""
        try:
            title_elem = card.find('h2', class_='jobTitle')
            company_elem = card.find('span', class_='companyName')
            location_elem = card.find('div', class_='companyLocation')
            salary_elem = card.find('span', class_='salary-snippet')
            link_elem = card.find('a', class_='jcs-JobTitle')
            
            job_data = {
                'title': title_elem.get_text(strip=True) if title_elem else '',
                'company': company_elem.get_text(strip=True) if company_elem else '',
                'location': location_elem.get_text(strip=True) if location_elem else '',
                'salary': salary_elem.get_text(strip=True) if salary_elem else '',
                'description': '',
                'skills': [],
                'posted_date': '',
                'url': 'https://www.indeed.com' + link_elem.get('href', '') if link_elem else '',
                'platform': 'Indeed'
            }
            
            return job_data
        except Exception as e:
            logger.error(f"Error parsing Indeed job card: {e}")
            return None

