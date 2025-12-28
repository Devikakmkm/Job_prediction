# Deployment Guide for Job Market Predictor

## Local Deployment

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Steps

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create Directories**
   ```bash
   mkdir -p data models
   ```

3. **Run the Application**
   ```bash
   streamlit run app.py
   ```

4. **Access the App**
   - Open your browser and go to `http://localhost:8501`

## Streamlit Cloud Deployment

### Method 1: Deploy from GitHub

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with your GitHub account
   - Click "New app"
   - Select your repository
   - Set main file path: `app.py`
   - Click "Deploy"

3. **Configure (if needed)**
   - Add environment variables in Streamlit Cloud settings if you have API keys
   - The app will automatically install dependencies from `requirements.txt`

### Method 2: Deploy from Local Files

1. **Install Streamlit**
   ```bash
   pip install streamlit
   ```

2. **Run Locally**
   ```bash
   streamlit run app.py
   ```

## Docker Deployment (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run:
```bash
docker build -t job-predictor .
docker run -p 8501:8501 job-predictor
```

## Environment Variables

Create a `.env` file (optional) for local development:

```
LINKEDIN_API_KEY=your_key_here
INDEED_API_KEY=your_key_here
MONGODB_URI=mongodb://localhost:27017/
```

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version: `python --version` (should be 3.10+)

2. **JobSpy Installation Issues**
   - JobSpy requires Python 3.10+
   - Try: `pip install --upgrade python-jobspy`

3. **Database Errors**
   - Ensure `data/` directory exists and is writable
   - Check file permissions

4. **Rate Limiting**
   - Job platforms may rate limit requests
   - Use proxies if needed (configure in JobSpy parameters)
   - Add delays between requests

5. **No Jobs Found**
   - Check your search terms
   - Verify platform availability in your region
   - Some platforms may require specific country codes

## Performance Optimization

1. **Caching**: The app uses Streamlit caching for better performance
2. **Database**: SQLite database stores historical data for faster queries
3. **Batch Processing**: Jobs are processed in batches to avoid memory issues

## Security Notes

- Never commit `.env` files with API keys
- Use Streamlit Cloud secrets for production deployments
- Be mindful of rate limits when scraping job platforms

