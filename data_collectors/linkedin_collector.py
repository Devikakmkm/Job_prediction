"""
LinkedIn job data collector
"""
from data_collectors.base_collector import BaseJobCollector
from bs4 import BeautifulSoup
import re
import logging

logger = logging.getLogger(__name__)

class LinkedInCollector(BaseJobCollector):
    """Collector for LinkedIn job postings"""
    
    def search_jobs(self, role, location, max_results=50):
        """Search LinkedIn jobs"""
        jobs = []
        
        try:
            # LinkedIn job search URL
            base_url = "https://www.linkedin.com/jobs/search"
            params = {
                'keywords': role,
                'location': location,
                'start': 0
            }
            
            # Note: LinkedIn requires authentication for full access
            # This is a simplified version - in production, use LinkedIn API
            response = self.make_request(base_url, params=params)
            
            if response:
                soup = BeautifulSoup(response.content, 'html.parser')
                job_cards = soup.find_all('div', class_='job-search-card')
                
                for card in job_cards[:max_results]:
                    try:
                        job_data = self.parse_linkedin_job(card)
                        if job_data:
                            jobs.append(job_data)
                    except Exception as e:
                        logger.error(f"Error parsing LinkedIn job: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error searching LinkedIn jobs: {e}")
        
        return jobs
    
    def parse_linkedin_job(self, card):
        """Parse LinkedIn job card"""
        try:
            title_elem = card.find('h3', class_='base-search-card__title')
            company_elem = card.find('h4', class_='base-search-card__subtitle')
            location_elem = card.find('span', class_='job-search-card__location')
            salary_elem = card.find('span', class_='job-search-card__salary-info')
            link_elem = card.find('a', class_='base-card__full-link')
            
            job_data = {
                'title': title_elem.get_text(strip=True) if title_elem else '',
                'company': company_elem.get_text(strip=True) if company_elem else '',
                'location': location_elem.get_text(strip=True) if location_elem else '',
                'salary': salary_elem.get_text(strip=True) if salary_elem else '',
                'description': '',
                'skills': [],
                'posted_date': '',
                'url': link_elem.get('href', '') if link_elem else '',
                'platform': 'LinkedIn'
            }
            
            return job_data
        except Exception as e:
            logger.error(f"Error parsing LinkedIn job card: {e}")
            return None

