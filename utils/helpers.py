"""
Helper utility functions
"""
import re
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

def clean_text(text):
    """Clean and normalize text"""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

def extract_salary(salary_text):
    """Extract salary range from text"""
    if not salary_text:
        return None, None
    
    # Pattern for salary like "₹18L - ₹25L" or "18L-25L"
    pattern = r'₹?\s*(\d+(?:\.\d+)?)\s*[Ll]?\s*[-–]\s*₹?\s*(\d+(?:\.\d+)?)\s*[Ll]?'
    match = re.search(pattern, salary_text)
    
    if match:
        min_sal = float(match.group(1))
        max_sal = float(match.group(2))
        return min_sal, max_sal
    
    # Pattern for single salary like "₹18L"
    pattern_single = r'₹?\s*(\d+(?:\.\d+)?)\s*[Ll]?'
    match_single = re.search(pattern_single, salary_text)
    
    if match_single:
        sal = float(match_single.group(1))
        return sal, sal
    
    return None, None

def calculate_saturation(total_jobs, historical_avg):
    """Calculate market saturation percentage"""
    if historical_avg == 0:
        return 0
    saturation = (total_jobs / historical_avg) * 100
    return min(100, max(0, saturation))

def format_salary(salary):
    """Format salary for display"""
    if salary is None:
        return "N/A"
    if salary >= 100:
        return f"₹{salary:.0f}L"
    return f"₹{salary:.1f}L"

def get_trend_indicator(current, previous):
    """Get trend indicator (↑↑, ↑, ↓, ↓↓)"""
    if previous == 0:
        return "→"
    
    change_pct = ((current - previous) / previous) * 100
    
    if change_pct > 20:
        return "↑↑"
    elif change_pct > 5:
        return "↑"
    elif change_pct < -20:
        return "↓↓"
    elif change_pct < -5:
        return "↓"
    else:
        return "→"

def parse_job_title(title):
    """Parse job title to extract role and location"""
    # Simple parsing - can be enhanced
    parts = title.split(',')
    role = parts[0].strip()
    location = parts[1].strip() if len(parts) > 1 else "Bangalore"
    return role, location

def calculate_skills_trend(skills_data):
    """Calculate trending skills from job postings"""
    if not skills_data:
        return {}
    
    # Count skill mentions
    skill_counts = {}
    for job in skills_data:
        for skill in job.get('skills', []):
            skill_counts[skill] = skill_counts.get(skill, 0) + 1
    
    # Calculate trends (simplified - in production, compare with historical data)
    sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
    
    trends = {}
    for i, (skill, count) in enumerate(sorted_skills):
        if i < len(sorted_skills) * 0.2:  # Top 20%
            trends[skill] = "↑↑"
        elif i < len(sorted_skills) * 0.5:  # Top 50%
            trends[skill] = "↑"
        elif i > len(sorted_skills) * 0.8:  # Bottom 20%
            trends[skill] = "↓↓"
        else:
            trends[skill] = "↓"
    
    return trends

def export_to_excel(data, filename):
    """Export data to Excel file"""
    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)
    return filename

