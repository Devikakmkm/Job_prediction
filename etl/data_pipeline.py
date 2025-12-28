"""
ETL Pipeline for job data processing
"""
import pandas as pd
import numpy as np
from datetime import datetime
import sqlite3
import json
import logging
from utils.helpers import clean_text, extract_salary, calculate_saturation

logger = logging.getLogger(__name__)

class ETLPipeline:
    """ETL Pipeline for job data"""
    
    def __init__(self, db_path='data/job_data.db'):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create jobs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                company TEXT,
                location TEXT,
                salary_min REAL,
                salary_max REAL,
                salary_text TEXT,
                description TEXT,
                skills TEXT,
                platform TEXT,
                url TEXT,
                posted_date TEXT,
                collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                role_category TEXT,
                location_normalized TEXT
            )
        ''')
        
        # Create historical stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historical_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT,
                location TEXT,
                date DATE,
                total_jobs INTEGER,
                avg_salary REAL,
                skills_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def extract(self, raw_jobs):
        """Extract and validate raw job data"""
        extracted = []
        
        for job in raw_jobs:
            if not job or not job.get('title'):
                continue
            
            # Handle both JobSpy format and custom format
            salary_text = job.get('salary', '')
            if not salary_text and job.get('salary_min') and job.get('salary_max'):
                salary_text = f"₹{job.get('salary_min', 0):.1f}L - ₹{job.get('salary_max', 0):.1f}L"
            
            extracted.append({
                'title': clean_text(job.get('title', '')),
                'company': clean_text(job.get('company', '')),
                'location': clean_text(job.get('location', '')),
                'salary': salary_text,
                'salary_min': job.get('salary_min'),
                'salary_max': job.get('salary_max'),
                'description': clean_text(job.get('description', '')),
                'skills': job.get('skills', []),
                'platform': job.get('platform', 'Unknown'),
                'url': job.get('url', '') or job.get('job_url', ''),
                'posted_date': job.get('posted_date', '')
            })
        
        return extracted
    
    def transform(self, extracted_jobs, role, location):
        """Transform extracted data"""
        transformed = []
        
        for job in extracted_jobs:
            # Extract salary (use existing values if available, otherwise parse)
            salary_min = job.get('salary_min')
            salary_max = job.get('salary_max')
            
            if salary_min is None or salary_max is None:
                salary_min, salary_max = extract_salary(job['salary'])
            
            # Normalize location
            location_norm = self._normalize_location(job['location'])
            
            # Extract skills from description if not provided
            skills = job.get('skills', [])
            if not skills:
                skills = self._extract_skills_from_text(job['description'])
            
            transformed_job = {
                'title': job['title'],
                'company': job['company'],
                'location': job['location'],
                'location_normalized': location_norm,
                'salary_min': salary_min,
                'salary_max': salary_max,
                'salary_text': job['salary'],
                'description': job['description'],
                'skills': json.dumps(skills),
                'platform': job['platform'],
                'url': job['url'],
                'posted_date': job['posted_date'],
                'role_category': role,
                'collected_at': datetime.now().isoformat()
            }
            
            transformed.append(transformed_job)
        
        return transformed
    
    def load(self, transformed_jobs):
        """Load transformed data into database"""
        if not transformed_jobs:
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for job in transformed_jobs:
            try:
                cursor.execute('''
                    INSERT INTO jobs (
                        title, company, location, salary_min, salary_max,
                        salary_text, description, skills, platform, url,
                        posted_date, role_category, location_normalized
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    job['title'], job['company'], job['location'],
                    job['salary_min'], job['salary_max'], job['salary_text'],
                    job['description'], job['skills'], job['platform'],
                    job['url'], job['posted_date'], job['role_category'],
                    job['location_normalized']
                ))
            except Exception as e:
                logger.error(f"Error loading job: {e}")
                continue
        
        conn.commit()
        conn.close()
    
    def process(self, raw_jobs, role, location):
        """Run complete ETL process"""
        logger.info(f"Processing {len(raw_jobs)} jobs for {role} in {location}")
        
        # Extract
        extracted = self.extract(raw_jobs)
        logger.info(f"Extracted {len(extracted)} valid jobs")
        
        # Transform
        transformed = self.transform(extracted, role, location)
        logger.info(f"Transformed {len(transformed)} jobs")
        
        # Load
        self.load(transformed)
        logger.info("Loaded jobs into database")
        
        return transformed
    
    def _normalize_location(self, location):
        """Normalize location names"""
        location = location.lower().strip()
        
        # Common location mappings
        mappings = {
            'bangalore': 'Bangalore',
            'bengaluru': 'Bangalore',
            'mumbai': 'Mumbai',
            'bombay': 'Mumbai',
            'delhi': 'Delhi',
            'ncr': 'Delhi',
            'hyderabad': 'Hyderabad',
            'chennai': 'Chennai',
            'madras': 'Chennai',
            'pune': 'Pune'
        }
        
        for key, value in mappings.items():
            if key in location:
                return value
        
        return location.title()
    
    def _extract_skills_from_text(self, text):
        """Extract skills from job description"""
        if not text:
            return []
        
        # Common tech skills
        skills_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue',
            'sql', 'mongodb', 'postgresql', 'mysql', 'redis',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'machine learning', 'deep learning', 'tensorflow', 'pytorch',
            'pandas', 'numpy', 'scikit-learn', 'tableau', 'power bi',
            'spark', 'hadoop', 'kafka', 'elasticsearch',
            'git', 'jenkins', 'ci/cd', 'agile', 'scrum'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skills_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))
    
    def get_historical_stats(self, role, location, days=30):
        """Get historical statistics"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                COUNT(*) as total_jobs,
                AVG((salary_min + salary_max) / 2) as avg_salary,
                date(collected_at) as date
            FROM jobs
            WHERE role_category = ? AND location_normalized = ?
            AND date(collected_at) >= date('now', '-' || ? || ' days')
            GROUP BY date(collected_at)
            ORDER BY date DESC
        '''
        
        df = pd.read_sql_query(query, conn, params=(role, location, days))
        conn.close()
        
        return df
    
    def save_historical_stats(self, role, location, stats):
        """Save historical statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO historical_stats (role, location, date, total_jobs, avg_salary, skills_data)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            role, location, datetime.now().date(),
            stats.get('total_jobs', 0),
            stats.get('avg_salary', 0),
            json.dumps(stats.get('skills_data', {}))
        ))
        
        conn.commit()
        conn.close()

