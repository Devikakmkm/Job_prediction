"""
Configuration file for Job Prediction App
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Job Platform URLs
JOB_PLATFORMS = {
    'linkedin': 'https://www.linkedin.com/jobs/search',
    'indeed': 'https://www.indeed.com/jobs',
    'glassdoor': 'https://www.glassdoor.com/Job/jobs.htm',
    'instahyre': 'https://www.instahyre.com/search',
    'internshala': 'https://internshala.com/internships',
    'naukri': 'https://www.naukri.com/jobs'
}

# API Keys (if available)
LINKEDIN_API_KEY = os.getenv('LINKEDIN_API_KEY', '')
INDEED_API_KEY = os.getenv('INDEED_API_KEY', '')

# Scraping Configuration
SCRAPING_CONFIG = {
    'delay': 2,  # seconds between requests
    'timeout': 30,
    'max_retries': 3,
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# Database Configuration
DATABASE_CONFIG = {
    'type': 'sqlite',  # or 'mongodb', 'postgresql'
    'sqlite_path': 'data/job_data.db',
    'mongodb_uri': os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'),
    'db_name': 'job_prediction'
}

# ML Model Configuration
ML_CONFIG = {
    'saturation_model_path': 'models/saturation_model.pkl',
    'salary_model_path': 'models/salary_model.pkl',
    'skills_model_path': 'models/skills_model.pkl',
    'retrain_interval_days': 7
}

# App Configuration
APP_CONFIG = {
    'cache_ttl': 3600,  # 1 hour
    'max_results': 100,
    'default_location': 'Bangalore',
    'supported_locations': ['Bangalore', 'Mumbai', 'Delhi', 'Hyderabad', 'Chennai', 'Pune']
}

