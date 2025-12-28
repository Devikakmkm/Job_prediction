"""
JobSpy-based job data collector
Uses the JobSpy library to collect jobs from multiple platforms
"""
from jobspy import scrape_jobs
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class JobSpyCollector:
    """Collector using JobSpy library for multiple job platforms"""
    
    def __init__(self, config=None):
        self.config = config or {}
        # Supported platforms in JobSpy
        self.supported_platforms = [
            'linkedin', 'indeed', 'glassdoor', 'zip_recruiter', 
            'google', 'naukri', 'bayt', 'bdjobs'
        ]
    
    def search_jobs(self, role, location, max_results=50, platforms=None, country='India'):
        """
        Search for jobs using JobSpy
        
        Args:
            role: Job role/title to search
            location: Location to search in
            max_results: Maximum number of results per platform
            platforms: List of platforms to search (default: all)
            country: Country code for Indeed/Glassdoor searches
        
        Returns:
            List of job dictionaries
        """
        if platforms is None:
            # Use all available platforms
            platforms = ['linkedin', 'indeed', 'glassdoor', 'naukri']
        
        # Filter to only supported platforms
        platforms = [p for p in platforms if p in self.supported_platforms]
        
        if not platforms:
            logger.warning("No valid platforms specified")
            return []
        
        jobs_list = []
        
        try:
            logger.info(f"Searching for '{role}' in '{location}' on platforms: {platforms}")
            
            # Prepare parameters for JobSpy
            jobspy_params = {
                'site_name': platforms,
                'search_term': role,
                'location': location,
                'results_wanted': max_results,
                'country_indeed': country,
                'hours_old': 168,  # Last 7 days
                'verbose': 1
            }
            
            # Scrape jobs using JobSpy
            jobs_df = scrape_jobs(**jobspy_params)
            
            if jobs_df is not None and len(jobs_df) > 0:
                logger.info(f"Found {len(jobs_df)} jobs from JobSpy")
                
                # Convert DataFrame to list of dictionaries
                jobs_list = self._convert_to_dict_list(jobs_df)
            else:
                logger.warning("No jobs found from JobSpy")
                
        except Exception as e:
            logger.error(f"Error searching jobs with JobSpy: {e}")
            # Return empty list on error
            return []
        
        return jobs_list
    
    def _convert_to_dict_list(self, jobs_df):
        """Convert JobSpy DataFrame to list of job dictionaries"""
        jobs_list = []
        
        for _, row in jobs_df.iterrows():
            try:
                # Extract salary information
                salary_text = ""
                salary_min = None
                salary_max = None
                
                if pd.notna(row.get('job_function')):
                    job_func = row['job_function']
                    if isinstance(job_func, dict):
                        min_amount = job_func.get('min_amount')
                        max_amount = job_func.get('max_amount')
                        interval = job_func.get('interval', 'yearly')
                        currency = job_func.get('currency', 'INR')
                        
                        if min_amount and max_amount:
                            # Convert to Lakhs if yearly
                            if interval == 'yearly':
                                salary_min = min_amount / 100000  # Convert to Lakhs
                                salary_max = max_amount / 100000
                                salary_text = f"₹{salary_min:.1f}L - ₹{salary_max:.1f}L"
                            else:
                                salary_min = min_amount
                                salary_max = max_amount
                                salary_text = f"{currency} {min_amount} - {max_amount} ({interval})"
                
                # Extract location
                location_str = ""
                if pd.notna(row.get('location')):
                    loc = row['location']
                    if isinstance(loc, dict):
                        city = loc.get('city', '')
                        state = loc.get('state', '')
                        country_loc = loc.get('country', '')
                        location_str = f"{city}, {state}, {country_loc}".strip(', ')
                    else:
                        location_str = str(loc)
                
                # Extract skills (if available, especially for Naukri)
                skills = []
                if pd.notna(row.get('skills')):
                    skills_data = row['skills']
                    if isinstance(skills_data, list):
                        skills = skills_data
                    elif isinstance(skills_data, str):
                        skills = [s.strip() for s in skills_data.split(',')]
                
                # Extract posted date
                posted_date = ""
                if pd.notna(row.get('date_posted')):
                    date_val = row['date_posted']
                    if isinstance(date_val, datetime):
                        posted_date = date_val.strftime('%Y-%m-%d')
                    else:
                        posted_date = str(date_val)
                
                # Determine platform from site_name
                platform = row.get('site_name', 'Unknown')
                if pd.isna(platform):
                    platform = 'Unknown'
                
                job_dict = {
                    'title': str(row.get('title', '')),
                    'company': str(row.get('company', '')),
                    'location': location_str,
                    'salary': salary_text,
                    'salary_min': salary_min,
                    'salary_max': salary_max,
                    'description': str(row.get('description', '')),
                    'skills': skills,
                    'platform': platform,
                    'url': str(row.get('job_url', '')),
                    'posted_date': posted_date,
                    'is_remote': bool(row.get('is_remote', False)),
                    'job_type': str(row.get('job_type', 'fulltime')),
                    'company_url': str(row.get('company_url', ''))
                }
                
                jobs_list.append(job_dict)
                
            except Exception as e:
                logger.error(f"Error converting job row: {e}")
                continue
        
        return jobs_list
    
    def search_all_platforms(self, role, location, max_results_per_platform=25):
        """Search all available platforms"""
        return self.search_jobs(
            role=role,
            location=location,
            max_results=max_results_per_platform,
            platforms=self.supported_platforms
        )

