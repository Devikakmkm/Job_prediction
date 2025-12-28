# Job Market Predictor 📊

A comprehensive Streamlit application that collects real-time job data from multiple platforms (LinkedIn, Indeed, Glassdoor, Naukri, etc.) and provides intelligent predictions about job market trends, salary insights, skills demand, and top hiring companies.

## Features

- 🔍 **Multi-Platform Job Collection**: Aggregates jobs from LinkedIn, Indeed, Glassdoor, Naukri, and more using [JobSpy](https://github.com/speedyapply/JobSpy)
- 📊 **Market Saturation Analysis**: Real-time calculation of job market saturation percentage
- 💰 **Salary Trend Prediction**: Historical salary analysis with trend indicators
- 🔥 **Skills Heatmap**: Identifies trending and declining skills in the job market
- 🏢 **Top Companies**: Lists companies actively hiring for the specified role
- 📥 **Data Export**: Export results to Excel format
- 🤖 **ML-Powered Predictions**: Uses machine learning models for accurate predictions

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Job_prediction
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create necessary directories:
```bash
mkdir -p data models
```

## Usage

### 🚀 Quick Start (Recommended)

**Easiest - Use the automated script:**
```cmd
cd D:\Job_prediction
python run.py
```

**Or double-click:** `start.bat` (Windows only)

**See `STEPS_TO_RUN.md` for detailed step-by-step instructions.**

### Manual Method

```cmd
cd D:\Job_prediction
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
mkdir data models
streamlit run app.py
```

### Running on Linux/Mac

```bash
cd /path/to/Job_prediction
python run.py
```

Or manually:
```bash
pip install -r requirements.txt
mkdir -p data models
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

**See `RUN_WINDOWS.md` for detailed Windows CMD instructions.**

### Using the App

1. **Enter Job Query**: Type in the format "Role, Location" (e.g., "Data Scientist, Bangalore")
   - Or use the sidebar inputs separately

2. **Select Platforms**: Choose which job platforms to search (LinkedIn, Indeed, Glassdoor, Naukri)

3. **Set Results Limit**: Adjust the maximum number of results per platform

4. **Click "Search Jobs"**: The app will:
   - Collect jobs from selected platforms
   - Process data through ETL pipeline
   - Generate predictions and insights
   - Display visualizations

### Output Features

- **Market Saturation**: Percentage showing current job availability vs historical average
- **Instant Alert**: "82% saturation | Apply NOW to 17 roles before 40% drop"
- **Skills Heatmap**: Shows trending skills with indicators (↑↑, ↑, ↓, ↓↓)
- **Salary Trends**: Current vs previous salary with percentage change
- **Top Companies**: List of companies actively hiring
- **Export Options**: Download top companies or all jobs as Excel

## Project Structure

```
Job_prediction/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── data_collectors/
│   ├── __init__.py
│   └── jobspy_collector.py     # JobSpy-based data collector
├── etl/
│   └── data_pipeline.py        # ETL pipeline for data processing
├── ml_models/
│   ├── __init__.py
│   └── predictor.py            # ML models for predictions
├── utils/
│   ├── __init__.py
│   └── helpers.py              # Helper functions
├── data/                       # SQLite database storage
└── models/                     # Trained ML models
```

## Configuration

Edit `config.py` to customize:
- Job platform URLs
- Database settings
- ML model paths
- App configuration (cache TTL, max results, etc.)

## Data Collection

The app uses [JobSpy](https://github.com/speedyapply/JobSpy) library which supports:
- LinkedIn
- Indeed
- Glassdoor
- ZipRecruiter
- Google Jobs
- Naukri (India)
- Bayt
- Bdjobs

## ETL Pipeline

The ETL pipeline performs:
1. **Extract**: Collects raw job data from multiple platforms
2. **Transform**: 
   - Cleans and normalizes data
   - Extracts salary information
   - Identifies skills from descriptions
   - Normalizes locations
3. **Load**: Stores processed data in SQLite database

## ML Models

- **Saturation Model**: Predicts market saturation based on historical data
- **Salary Model**: Forecasts salary trends using Random Forest
- **Skills Analysis**: Identifies trending skills using frequency analysis

## Deployment on Streamlit Cloud

1. **Push to GitHub**: 
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file path: `app.py`
   - Click "Deploy"

3. **Environment Variables** (if needed):
   - Add any API keys or secrets in Streamlit Cloud settings

## Limitations

- **Rate Limiting**: Job platforms may rate limit requests. Use proxies if needed (configure in JobSpy)
- **Data Availability**: Some platforms may have limited data availability
- **Location Support**: Some platforms support specific countries only

## Notes

- LinkedIn requires authentication for full access (consider using LinkedIn API)
- Indeed searches descriptions too, use specific search terms for better results
- Results are cached to improve performance
- Database stores historical data for trend analysis

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Acknowledgments

- [JobSpy](https://github.com/speedyapply/JobSpy) for job scraping functionality
- Streamlit for the web framework
- All the job platforms for providing job data

