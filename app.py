"""
Streamlit App for Job Market Prediction
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import json
import logging
import sys

# Import custom modules with error handling
try:
    from data_collectors.jobspy_collector import JobSpyCollector
    from etl.data_pipeline import ETLPipeline
    from ml_models.predictor import JobMarketPredictor
    from utils.helpers import format_salary, export_to_excel, parse_job_title
    import config
except ImportError as e:
    st.error(f"Error importing modules: {e}")
    st.stop()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Job Market Predictor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'jobs_data' not in st.session_state:
    st.session_state.jobs_data = []
if 'predictions' not in st.session_state:
    st.session_state.predictions = {}

# Create necessary directories
os.makedirs('data', exist_ok=True)
os.makedirs('models', exist_ok=True)

# Initialize components
@st.cache_resource
def get_collector():
    return JobSpyCollector(config.SCRAPING_CONFIG)

@st.cache_resource
def get_etl_pipeline():
    return ETLPipeline(config.DATABASE_CONFIG['sqlite_path'])

@st.cache_resource
def get_predictor():
    return JobMarketPredictor(config.DATABASE_CONFIG['sqlite_path'])

def main():
    # Header with better styling
    st.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='color: #1f77b4; margin-bottom: 10px;'>📊 Job Market Predictor</h1>
        <p style='font-size: 1.1em; color: #666;'>Get real-time job market insights and predictions</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("🔍 Search Jobs")
        st.markdown("---")
        
        # Job Role Input
        st.markdown("### 💼 Job Role")
        role = st.text_input(
            "Enter job title or role",
            value="Data Scientist",
            placeholder="e.g., Software Engineer, Data Analyst, Product Manager",
            help="Enter the job title you're looking for",
            label_visibility="collapsed"
        )
        
        # Location Input
        st.markdown("### 📍 Location")
        location = st.selectbox(
            "Select location",
            options=config.APP_CONFIG['supported_locations'],
            index=0,
            help="Choose the city where you want to search for jobs",
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Platform selection
        st.markdown("### 🌐 Job Platforms")
        platforms = st.multiselect(
            "Select platforms to search",
            options=['linkedin', 'indeed', 'glassdoor', 'naukri'],
            default=['linkedin', 'indeed', 'glassdoor'],
            help="Choose which job platforms to search",
            label_visibility="collapsed"
        )
        
        if not platforms:
            st.warning("⚠️ Please select at least one platform")
        
        st.markdown("---")
        
        # Results limit
        st.markdown("### 📊 Results")
        max_results = st.slider(
            "Maximum results per platform",
            min_value=10,
            max_value=50,
            value=25,
            step=5,
            help="Number of jobs to fetch from each platform",
            label_visibility="visible"
        )
        
        st.markdown("---")
        
        # Search button
        search_button = st.button(
            "🔍 Search Jobs",
            type="primary",
            use_container_width=True,
            help="Click to start searching for jobs"
        )
        
        st.markdown("---")
        
        # Features info
        with st.expander("📈 What you'll get"):
            st.markdown("""
            - **Market Saturation**: Real-time job availability percentage
            - **Salary Trends**: Historical salary analysis with predictions
            - **Skills Heatmap**: Trending and declining skills analysis
            - **Top Companies**: Companies actively hiring
            - **Export Data**: Download results as Excel
            """)
    
    # Main content area
    if not role or not role.strip():
        st.info("👈 Please enter a job role in the sidebar to get started")
        st.markdown("---")
        st.markdown("### 💡 Example Searches")
        example_cols = st.columns(3)
        with example_cols[0]:
            st.markdown("""
            **Data Science**
            - Data Scientist
            - Data Analyst
            - ML Engineer
            """)
        with example_cols[1]:
            st.markdown("""
            **Software Development**
            - Software Engineer
            - Full Stack Developer
            - Backend Developer
            """)
        with example_cols[2]:
            st.markdown("""
            **Other Roles**
            - Product Manager
            - Business Analyst
            - DevOps Engineer
            """)
        return
    
    if search_button and role and location:
        with st.spinner("🔍 Collecting job data from multiple platforms..."):
            try:
                # Initialize components
                collector = get_collector()
                etl_pipeline = get_etl_pipeline()
                predictor = get_predictor()
                
                # Collect jobs
                jobs = collector.search_jobs(
                    role=role,
                    location=location,
                    max_results=max_results,
                    platforms=platforms if platforms else None,
                    country='India'
                )
                
                if not jobs:
                    st.warning("⚠️ **No jobs found**")
                    st.info("""
                    💡 **Tips to find more jobs:**
                    - Try different job titles or keywords
                    - Check if selected platforms are available in your region
                    - Increase the max results limit
                    - Try searching without location filter
                    """)
                    return
                
                # Process through ETL pipeline
                processed_jobs = etl_pipeline.process(jobs, role, location)
                st.session_state.jobs_data = processed_jobs
                
                # Get historical data
                historical_data = etl_pipeline.get_historical_stats(role, location, days=30)
                
                # Train/load ML models if historical data available
                if historical_data is not None and len(historical_data) >= 10:
                    predictor.load_models()
                    if len(historical_data) >= 20:  # Only retrain if enough data
                        predictor.train_models(historical_data, retrain=False)
                
                # Generate predictions
                current_jobs_count = len(processed_jobs)
                saturation = predictor.calculate_saturation(current_jobs_count, historical_data)
                
                # Calculate average salary
                salaries = [j for j in processed_jobs if j.get('salary_min') is not None and j.get('salary_max') is not None]
                avg_salary = None
                if salaries:
                    avg_salary = sum([(j['salary_min'] + j['salary_max']) / 2 for j in salaries]) / len(salaries)
                
                # Salary trend with ML predictions
                salary_trend = predictor.predict_salary_trend(avg_salary, historical_data)
                
                # Future job predictions
                future_jobs = predictor.predict_future_jobs(historical_data, days_ahead=7)
                
                # Skills analysis
                skills_trend = predictor.analyze_skills_trend(processed_jobs, historical_data)
                
                # Top companies
                top_companies = predictor.get_top_companies(processed_jobs, top_n=10)
                
                # Drop prediction
                drop_pct = predictor.predict_drop_percentage(saturation, historical_data)
                
                # Store predictions
                st.session_state.predictions = {
                    'saturation': saturation,
                    'current_jobs': current_jobs_count,
                    'drop_pct': drop_pct,
                    'salary_trend': salary_trend,
                    'skills_trend': skills_trend,
                    'top_companies': top_companies,
                    'avg_salary': avg_salary,
                    'future_jobs': future_jobs,
                    'historical_data': historical_data,
                    'model_metrics': predictor.model_metrics
                }
                
                st.success(f"✅ **Search Complete!** Found **{current_jobs_count} jobs** for **{role}** in **{location}**")
                st.markdown("---")
                
            except Exception as e:
                error_msg = str(e)
                st.error(f"❌ Error: {error_msg}")
                logger.error(f"Error in main search: {e}", exc_info=True)
                # Show helpful error message
                if "jobspy" in error_msg.lower() or "jobspy" in str(type(e)).lower():
                    st.info("💡 Tip: Make sure python-jobspy is installed: `pip install python-jobspy`")
                elif "import" in error_msg.lower():
                    st.info("💡 Tip: Make sure all dependencies are installed: `pip install -r requirements.txt`")
                return
    
    # Display results
    if st.session_state.predictions:
        display_results(role, location)
    
    # Display cached data if available
    elif st.session_state.jobs_data:
        st.info("💡 Click **'🔍 Search Jobs'** in the sidebar to get fresh predictions")

def display_results(role, location):
    """Display prediction results"""
    predictions = st.session_state.predictions
    jobs_data = st.session_state.jobs_data
    
    # Header metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Market Saturation",
            f"{predictions['saturation']:.0f}%",
            help="Percentage of current job availability vs historical average"
        )
    
    with col2:
        st.metric(
            "Available Jobs",
            predictions['current_jobs'],
            help="Total jobs found across all platforms"
        )
    
    with col3:
        salary_trend = predictions['salary_trend']
        salary_val = format_salary(salary_trend['current'])
        change = salary_trend['change_pct']
        st.metric(
            "Avg Salary",
            salary_val,
            delta=f"{change:+.1f}%",
            help="Average salary with trend"
        )
    
    with col4:
        st.metric(
            "Potential Drop",
            f"{predictions['drop_pct']}%",
            help="Predicted drop in job availability"
        )
    
    st.markdown("---")
    
    # Main insights
    st.subheader("📊 Key Insights")
    
    # Saturation and action alert
    saturation = predictions['saturation']
    drop_pct = predictions['drop_pct']
    current_jobs = predictions['current_jobs']
    
    if saturation >= 80:
        st.warning(f"⚠️ **{saturation:.0f}% saturation** | Apply NOW to {current_jobs} roles before {drop_pct}% drop")
    elif saturation >= 60:
        st.info(f"ℹ️ **{saturation:.0f}% saturation** | {current_jobs} roles available")
    else:
        st.success(f"✅ **{saturation:.0f}% saturation** | Market is less competitive")
    
    # Time Series Analysis
    historical_data = predictions.get('historical_data')
    if historical_data is not None and len(historical_data) > 0:
        st.subheader("📈 Historical Trends & Future Predictions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Job count time series
            try:
                hist_df = historical_data.copy()
                if 'date' in hist_df.columns:
                    hist_df['date'] = pd.to_datetime(hist_df['date'])
                    hist_df = hist_df.sort_values('date')
                else:
                    # Create date column if missing
                    hist_df['date'] = pd.date_range(end=datetime.now(), periods=len(hist_df), freq='D')
            except Exception as e:
                logger.warning(f"Error processing historical data: {e}")
                hist_df = historical_data.copy()
            
            fig_jobs_ts = go.Figure()
            fig_jobs_ts.add_trace(go.Scatter(
                x=hist_df['date'],
                y=hist_df['total_jobs'],
                mode='lines+markers',
                name='Historical Jobs',
                line=dict(color='#1f77b4', width=2)
            ))
            
            # Add current point
            fig_jobs_ts.add_trace(go.Scatter(
                x=[datetime.now()],
                y=[predictions['current_jobs']],
                mode='markers',
                name='Current',
                marker=dict(size=12, color='red', symbol='star')
            ))
            
            # Add future predictions if available
            future_jobs = predictions.get('future_jobs')
            if future_jobs:
                future_dates = pd.date_range(start=datetime.now(), periods=len(future_jobs)+1, freq='D')[1:]
                fig_jobs_ts.add_trace(go.Scatter(
                    x=future_dates,
                    y=future_jobs,
                    mode='lines+markers',
                    name='Predicted (Next 7 Days)',
                    line=dict(color='green', width=2, dash='dash')
                ))
            
            fig_jobs_ts.update_layout(
                title="Job Availability Trend",
                xaxis_title="Date",
                yaxis_title="Number of Jobs",
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig_jobs_ts, use_container_width=True)
        
        with col2:
            # Salary time series
            if 'avg_salary' in hist_df.columns:
                fig_salary_ts = go.Figure()
                fig_salary_ts.add_trace(go.Scatter(
                    x=hist_df['date'],
                    y=hist_df['avg_salary'],
                    mode='lines+markers',
                    name='Historical Salary',
                    line=dict(color='#ff7f0e', width=2),
                    fill='tonexty'
                ))
                
                # Add predicted salary
                salary_trend = predictions['salary_trend']
                if salary_trend.get('predicted_next'):
                    fig_salary_ts.add_trace(go.Scatter(
                        x=[datetime.now() + timedelta(days=1)],
                        y=[salary_trend['predicted_next']],
                        mode='markers',
                        name='Predicted',
                        marker=dict(size=12, color='green', symbol='star')
                    ))
                
                fig_salary_ts.update_layout(
                    title="Salary Trend Over Time",
                    xaxis_title="Date",
                    yaxis_title="Average Salary (Lakhs)",
                    height=400,
                    hovermode='x unified'
                )
                st.plotly_chart(fig_salary_ts, use_container_width=True)
    
    # Skills Heatmap
    st.subheader("🔥 Skills Heatmap & Demand Analysis")
    skills_trend = predictions['skills_trend']
    
    if skills_trend:
        # Prepare data for visualization
        skills_df = pd.DataFrame([
            {
                'Skill': skill,
                'Count': data['count'],
                'Percentage': data['percentage'],
                'Trend': data['trend'],
                'Demand Score': data.get('demand_score', data['count']),
                'Growth Rate': data.get('growth_rate', 1.0)
            }
            for skill, data in list(skills_trend.items())[:20]
        ])
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Skills heatmap using demand score
            fig_heatmap = px.imshow(
                skills_df[['Count', 'Percentage', 'Demand Score']].T,
                labels=dict(x="Skill", y="Metric", color="Value"),
                x=skills_df['Skill'],
                y=['Count', 'Percentage', 'Demand Score'],
                color_continuous_scale='YlOrRd',
                title="Skills Demand Heatmap",
                aspect="auto"
            )
            fig_heatmap.update_layout(height=400)
            st.plotly_chart(fig_heatmap, use_container_width=True)
        
        with col2:
            # Skills bar chart with trends
            fig_skills = px.bar(
                skills_df.head(15),
                x='Skill',
                y='Demand Score',
                color='Trend',
                color_discrete_map={
                    '↑↑': '#00ff00',
                    '↑': '#90ee90',
                    '→': '#ffff00',
                    '↓': '#ffa500',
                    '↓↓': '#ff0000'
                },
                title="Top 15 Skills by Demand Score",
                text='Count'
            )
            fig_skills.update_traces(textposition='outside')
            fig_skills.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig_skills, use_container_width=True)
        
        # Skills trend indicators
        st.markdown("#### Skill Trends")
        cols = st.columns(4)
        for idx, (skill, data) in enumerate(list(skills_trend.items())[:12]):
            with cols[idx % 4]:
                trend_emoji = {
                    '↑↑': '🟢',
                    '↑': '🟡',
                    '→': '⚪',
                    '↓': '🟠',
                    '↓↓': '🔴'
                }.get(data['trend'], '⚪')
                st.markdown(f"**{skill}** {data['trend']} {trend_emoji} (Score: {data.get('demand_score', data['count'])})")
    else:
        st.info("No skills data available")
    
    # Salary Trends with ML Predictions
    st.subheader("💰 Salary Trends & Predictions")
    salary_trend = predictions['salary_trend']
    
    # Key Salary Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Current Average",
            format_salary(salary_trend['current']),
            delta=f"{salary_trend['change_pct']:+.1f}%",
            help="Current average salary"
        )
    
    with col2:
        predicted = salary_trend.get('predicted_next', salary_trend['current'])
        st.metric(
            "Predicted Next",
            format_salary(predicted),
            help="ML-predicted salary for next period"
        )
    
    with col3:
        confidence = salary_trend.get('confidence', 0)
        st.metric(
            "Prediction Confidence",
            f"{confidence:.1f}%",
            help="ML model confidence in prediction"
        )
    
    with col4:
        salaries = [j for j in jobs_data if j.get('salary_min') is not None and j.get('salary_max') is not None]
        if salaries:
            salary_midpoints = [(j['salary_min'] + j['salary_max']) / 2 for j in salaries]
            median_salary = np.median(salary_midpoints)
            st.metric(
                "Median Salary",
                format_salary(median_salary),
                help="Median salary across all jobs"
            )
        else:
            st.metric("Median Salary", "N/A")
    
    # Salary Statistics
    salaries = [j for j in jobs_data if j.get('salary_min') is not None and j.get('salary_max') is not None]
    if salaries:
        salary_midpoints = [(j['salary_min'] + j['salary_max']) / 2 for j in salaries]
        salary_mins = [j['salary_min'] for j in salaries]
        salary_maxs = [j['salary_max'] for j in salaries]
        
        # Calculate percentiles
        p25 = np.percentile(salary_midpoints, 25)
        p50 = np.percentile(salary_midpoints, 50)
        p75 = np.percentile(salary_midpoints, 75)
        p90 = np.percentile(salary_midpoints, 90)
        
        st.markdown("#### 📊 Salary Percentiles")
        percentile_cols = st.columns(4)
        with percentile_cols[0]:
            st.metric("25th Percentile", format_salary(p25))
        with percentile_cols[1]:
            st.metric("50th Percentile (Median)", format_salary(p50))
        with percentile_cols[2]:
            st.metric("75th Percentile", format_salary(p75))
        with percentile_cols[3]:
            st.metric("90th Percentile", format_salary(p90))
        
        # Salary Distribution Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Histogram with percentiles
            salary_df = pd.DataFrame({'Salary (Lakhs)': salary_midpoints})
            fig_salary = px.histogram(
                salary_df,
                x='Salary (Lakhs)',
                nbins=20,
                title="Salary Distribution with Percentiles",
                marginal="box"
            )
            # Add percentile lines
            fig_salary.add_vline(x=p25, line_dash="dash", line_color="orange", annotation_text="P25")
            fig_salary.add_vline(x=p50, line_dash="dash", line_color="green", annotation_text="P50")
            fig_salary.add_vline(x=p75, line_dash="dash", line_color="blue", annotation_text="P75")
            fig_salary.update_layout(height=400)
            st.plotly_chart(fig_salary, use_container_width=True)
        
        with col2:
            # Violin plot for salary distribution
            fig_violin = go.Figure()
            fig_violin.add_trace(go.Violin(
                y=salary_midpoints,
                box_visible=True,
                meanline_visible=True,
                name='Salary Distribution'
            ))
            fig_violin.update_layout(
                title="Salary Distribution (Violin Plot)",
                yaxis_title="Salary (Lakhs)",
                height=400
            )
            st.plotly_chart(fig_violin, use_container_width=True)
        
        # Salary Range Analysis
        st.markdown("#### 📈 Salary Range Analysis")
        range_col1, range_col2 = st.columns(2)
        
        with range_col1:
            # Box plot with salary ranges
            salary_ranges = []
            for j in salaries:
                salary_ranges.append({
                    'Min': j['salary_min'],
                    'Max': j['salary_max'],
                    'Mid': (j['salary_min'] + j['salary_max']) / 2,
                    'Range': j['salary_max'] - j['salary_min']
                })
            
            ranges_df = pd.DataFrame(salary_ranges)
            
            fig_range = go.Figure()
            fig_range.add_trace(go.Box(
                y=ranges_df['Mid'],
                name='Salary Midpoint',
                boxmean='sd',
                boxpoints='outliers'
            ))
            fig_range.update_layout(
                title="Salary Range Analysis",
                yaxis_title="Salary (Lakhs)",
                height=350
            )
            st.plotly_chart(fig_range, use_container_width=True)
        
        with range_col2:
            # Salary range distribution
            fig_range_dist = px.histogram(
                ranges_df,
                x='Range',
                nbins=15,
                title="Salary Range Distribution",
                labels={'Range': 'Salary Range (Lakhs)'}
            )
            fig_range_dist.update_layout(height=350)
            st.plotly_chart(fig_range_dist, use_container_width=True)
        
        # Salary Summary Statistics
        st.markdown("#### 📋 Salary Summary Statistics")
        summary_data = {
            'Metric': ['Minimum', '25th Percentile', 'Median', '75th Percentile', '90th Percentile', 'Maximum', 'Mean', 'Std Deviation'],
            'Value (Lakhs)': [
                round(min(salary_midpoints), 1),
                round(p25, 1),
                round(p50, 1),
                round(p75, 1),
                round(p90, 1),
                round(max(salary_midpoints), 1),
                round(np.mean(salary_midpoints), 1),
                round(np.std(salary_midpoints), 1)
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
    else:
        st.info("No salary data available for detailed analysis")
    
    # Model Performance Metrics
    model_metrics = predictions.get('model_metrics', {})
    if model_metrics:
        st.markdown("#### 🤖 ML Model Performance")
        cols = st.columns(len(model_metrics))
        for idx, (model_name, metrics) in enumerate(model_metrics.items()):
            with cols[idx]:
                st.markdown(f"**{model_name.replace('_', ' ').title()}**")
                st.metric("R² Score", f"{metrics.get('r2', 0):.3f}")
                st.metric("MAE", f"{metrics.get('mae', 0):.2f}")
    
    # Top Companies with Enhanced Visualization
    st.subheader("🏢 Top Companies Hiring NOW")
    top_companies = predictions['top_companies']
    
    if top_companies:
        companies_df = pd.DataFrame(top_companies)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Bubble chart: jobs vs salary
            if 'avg_salary' in companies_df.columns:
                fig_bubble = px.scatter(
                    companies_df.head(10),
                    x='jobs',
                    y='avg_salary',
                    size='score',
                    hover_name='company',
                    title="Companies: Jobs vs Salary (Bubble Size = Score)",
                    labels={'jobs': 'Number of Jobs', 'avg_salary': 'Avg Salary (Lakhs)'},
                    size_max=60
                )
                fig_bubble.update_layout(height=400)
                st.plotly_chart(fig_bubble, use_container_width=True)
        
        with col2:
            # Horizontal bar chart
            fig_companies = px.bar(
                companies_df.head(10).sort_values('score', ascending=True),
                x='score',
                y='company',
                orientation='h',
                color='jobs',
                color_continuous_scale='Blues',
                title="Top Companies by Score",
                labels={'score': 'Company Score', 'company': 'Company'}
            )
            fig_companies.update_layout(height=400)
            st.plotly_chart(fig_companies, use_container_width=True)
        
        # Company cards with scores
        st.markdown("#### Company Details")
        cols = st.columns(5)
        for idx, company in enumerate(top_companies[:10]):
            with cols[idx % 5]:
                st.markdown(f"""
                **{company['company']}**  
                📊 {company['jobs']} jobs  
                💰 {format_salary(company.get('avg_salary', 0))}  
                ⭐ Score: {company.get('score', 0):.1f}
                """)
    else:
        st.info("No company data available")
    
    # Platform Insights - Comprehensive Analysis
    st.subheader("📱 Platform Insights & Analysis")
    platform_data = {}
    
    # Collect platform statistics
    for job in jobs_data:
        platform = job.get('platform', 'Unknown')
        if platform not in platform_data:
            platform_data[platform] = {
                'jobs': 0,
                'salaries': [],
                'salary_min': [],
                'salary_max': []
            }
        
        platform_data[platform]['jobs'] += 1
        
        if job.get('salary_min') is not None and job.get('salary_max') is not None:
            platform_data[platform]['salaries'].append((job['salary_min'] + job['salary_max']) / 2)
            platform_data[platform]['salary_min'].append(job['salary_min'])
            platform_data[platform]['salary_max'].append(job['salary_max'])
    
    if platform_data:
        # Create comprehensive platform dataframe
        platform_stats = []
        for platform, data in platform_data.items():
            avg_salary = np.mean(data['salaries']) if data['salaries'] else 0
            min_salary = np.mean(data['salary_min']) if data['salary_min'] else 0
            max_salary = np.mean(data['salary_max']) if data['salary_max'] else 0
            salary_range = max_salary - min_salary if max_salary > 0 else 0
            
            platform_stats.append({
                'Platform': platform,
                'Jobs': data['jobs'],
                'Avg Salary': round(avg_salary, 1),
                'Min Salary': round(min_salary, 1),
                'Max Salary': round(max_salary, 1),
                'Salary Range': round(salary_range, 1),
                'Jobs with Salary': len(data['salaries'])
            })
        
        platform_df = pd.DataFrame(platform_stats)
        platform_df = platform_df.sort_values('Jobs', ascending=False)
        
        # Display key metrics
        st.markdown("#### 📊 Platform Statistics")
        st.dataframe(
            platform_df.style.format({
                'Avg Salary': '{:.1f}L',
                'Min Salary': '{:.1f}L',
                'Max Salary': '{:.1f}L',
                'Salary Range': '{:.1f}L'
            }),
            use_container_width=True,
            hide_index=True
        )
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Jobs by Platform - Pie Chart
            fig_pie = px.pie(
                platform_df,
                values='Jobs',
                names='Platform',
                title="Job Distribution by Platform",
                hole=0.4
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Jobs by Platform - Bar Chart
            fig_jobs = px.bar(
                platform_df.sort_values('Jobs', ascending=True),
                x='Jobs',
                y='Platform',
                orientation='h',
                title="Job Count by Platform",
                color='Jobs',
                color_continuous_scale='Blues',
                text='Jobs'
            )
            fig_jobs.update_traces(textposition='outside')
            fig_jobs.update_layout(height=400)
            st.plotly_chart(fig_jobs, use_container_width=True)
        
        # Salary Analysis by Platform
        if any(data['salaries'] for data in platform_data.values()):
            st.markdown("#### 💰 Salary Analysis by Platform")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Average Salary by Platform
                salary_platform_df = platform_df[platform_df['Avg Salary'] > 0].sort_values('Avg Salary', ascending=True)
                if len(salary_platform_df) > 0:
                    fig_salary_platform = px.bar(
                        salary_platform_df,
                        x='Avg Salary',
                        y='Platform',
                        orientation='h',
                        title="Average Salary by Platform",
                        color='Avg Salary',
                        color_continuous_scale='Greens',
                        text='Avg Salary'
                    )
                    fig_salary_platform.update_traces(texttemplate='%{text:.1f}L', textposition='outside')
                    fig_salary_platform.update_layout(height=350)
                    st.plotly_chart(fig_salary_platform, use_container_width=True)
            
            with col2:
                # Salary Range by Platform
                range_platform_df = platform_df[platform_df['Salary Range'] > 0].sort_values('Salary Range', ascending=True)
                if len(range_platform_df) > 0:
                    fig_range_platform = px.bar(
                        range_platform_df,
                        x='Salary Range',
                        y='Platform',
                        orientation='h',
                        title="Salary Range by Platform",
                        color='Salary Range',
                        color_continuous_scale='Oranges',
                        text='Salary Range'
                    )
                    fig_range_platform.update_traces(texttemplate='%{text:.1f}L', textposition='outside')
                    fig_range_platform.update_layout(height=350)
                    st.plotly_chart(fig_range_platform, use_container_width=True)
            
            # Platform Comparison: Jobs vs Salary
            st.markdown("#### 📈 Platform Comparison: Jobs vs Salary")
            comparison_df = platform_df[platform_df['Avg Salary'] > 0].copy()
            if len(comparison_df) > 0:
                fig_comparison = px.scatter(
                    comparison_df,
                    x='Jobs',
                    y='Avg Salary',
                    size='Salary Range',
                    color='Platform',
                    hover_name='Platform',
                    hover_data=['Min Salary', 'Max Salary', 'Jobs with Salary'],
                    title="Platform Comparison: Job Count vs Average Salary",
                    labels={'Jobs': 'Number of Jobs', 'Avg Salary': 'Average Salary (Lakhs)'},
                    size_max=60
                )
                fig_comparison.update_layout(height=500)
                st.plotly_chart(fig_comparison, use_container_width=True)
            
            # Platform Insights Summary
            st.markdown("#### 🎯 Platform Insights Summary")
            insight_cols = st.columns(3)
            
            with insight_cols[0]:
                best_jobs_platform = platform_df.loc[platform_df['Jobs'].idxmax()]
                st.metric(
                    "Most Jobs",
                    best_jobs_platform['Platform'],
                    f"{best_jobs_platform['Jobs']} jobs"
                )
            
            with insight_cols[1]:
                if len(platform_df[platform_df['Avg Salary'] > 0]) > 0:
                    best_salary_platform = platform_df[platform_df['Avg Salary'] > 0].loc[platform_df[platform_df['Avg Salary'] > 0]['Avg Salary'].idxmax()]
                    st.metric(
                        "Highest Salary",
                        best_salary_platform['Platform'],
                        f"{best_salary_platform['Avg Salary']:.1f}L avg"
                    )
                else:
                    st.metric("Highest Salary", "N/A", "No data")
            
            with insight_cols[2]:
                total_jobs = platform_df['Jobs'].sum()
                st.metric(
                    "Total Jobs",
                    total_jobs,
                    f"Across {len(platform_df)} platforms"
                )
    
    # Job Listings Table
    st.subheader("📋 Job Listings")
    
    if jobs_data:
        # Prepare DataFrame for display
        display_jobs = []
        for job in jobs_data[:50]:  # Show top 50
            display_jobs.append({
                'Title': job['title'],
                'Company': job['company'],
                'Location': job['location'],
                'Salary': job['salary_text'] or 'Not specified',
                'Platform': job['platform'],
                'URL': job['url']
            })
        
        jobs_df = pd.DataFrame(display_jobs)
        st.dataframe(jobs_df, use_container_width=True, hide_index=True)
        
        # Export button
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Export Top 10 Companies", use_container_width=True):
                top_companies_df = pd.DataFrame(top_companies[:10])
                filename = f"top_companies_{role.replace(' ', '_')}_{location}_{datetime.now().strftime('%Y%m%d')}.xlsx"
                export_to_excel(top_companies_df.to_dict('records'), filename)
                st.success(f"✅ Exported to {filename}")
        
        with col2:
            if st.button("📥 Export All Jobs", use_container_width=True):
                filename = f"jobs_{role.replace(' ', '_')}_{location}_{datetime.now().strftime('%Y%m%d')}.xlsx"
                export_to_excel(display_jobs, filename)
                st.success(f"✅ Exported to {filename}")

if __name__ == "__main__":
    main()

