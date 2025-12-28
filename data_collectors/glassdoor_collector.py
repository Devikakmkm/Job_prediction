"""
Glassdoor job data collector
"""
from data_collectors.base_collector import BaseJobCollector
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class GlassdoorCollector(BaseJobCollector):
    """Collector for Glassdoor job postings"""
    
    def search_jobs(self, role, location, max_results=50):
        """Search Glassdoor jobs"""
        jobs = []
        
        try:
            base_url = "https://www.glassdoor.com/Job/jobs.htm"
            params = {
                'sc.keyword': role,
                'locT': 'C',
                'locId': location
            }
            
            response = self.make_request(base_url, params=params)
            
            if response:
                soup = BeautifulSoup(response.content, 'html.parser')
                job_cards = soup.find_all('li', class_='react-job-listing')
                
                for card in job_cards[:max_results]:
                    try:
                        job_data = self.parse_glassdoor_job(card)
                        if job_data:
                            jobs.append(job_data)
                    except Exception as e:
                        logger.error(f"Error parsing Glassdoor job: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error searching Glassdoor jobs: {e}")
        
        return jobs
    
    def parse_glassdoor_job(self, card):
        """Parse Glassdoor job card"""
        try:
            title_elem = card.find('a', class_='jobLink')
            company_elem = card.find('div', class_='employerName')
            location_elem = card.find('span', class_='loc')
            salary_elem = card.find('span', class_='salaryText')
            
            job_data = {
                'title': title_elem.get_text(strip=True) if title_elem else '',
                'company': company_elem.get_text(strip=True) if company_elem else '',
                'location': location_elem.get_text(strip=True) if location_elem else '',
                'salary': salary_elem.get_text(strip=True) if salary_elem else '',
                'description': '',
                'skills': [],
                'posted_date': '',
                'url': 'https://www.glassdoor.com' + title_elem.get('href', '') if title_elem else '',
                'platform': 'Glassdoor'
            }
            
            return job_data
        except Exception as e:
            logger.error(f"Error parsing Glassdoor job card: {e}")
            return None

