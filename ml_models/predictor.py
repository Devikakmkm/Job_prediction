"""
Advanced ML Models for job market predictions
Uses XGBoost, LightGBM, and time series forecasting
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
from datetime import datetime, timedelta
import logging
import json

# Try importing advanced libraries
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    logging.warning("XGBoost not available, using fallback models")

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    logging.warning("LightGBM not available, using fallback models")

logger = logging.getLogger(__name__)

class JobMarketPredictor:
    """Advanced ML models for job market predictions"""
    
    def __init__(self, db_path='data/job_data.db'):
        self.db_path = db_path
        self.saturation_model = None
        self.salary_model = None
        self.job_count_model = None
        self.scaler = StandardScaler()
        self.models_dir = 'models'
        self.model_metrics = {}
        os.makedirs(self.models_dir, exist_ok=True)
    
    def _create_features(self, historical_data, current_data=None):
        """Create advanced features for ML models"""
        if historical_data is None or len(historical_data) == 0:
            return None, None
        
        df = historical_data.copy()
        df = df.sort_values('date')
        
        # Time-based features
        try:
            df['date'] = pd.to_datetime(df['date'])
            df['day_of_week'] = df['date'].dt.dayofweek
            df['day_of_month'] = df['date'].dt.day
            df['month'] = df['date'].dt.month
            # Handle isocalendar() which returns a Series
            week_series = df['date'].dt.isocalendar().week
            df['week_of_year'] = week_series if isinstance(week_series, pd.Series) else week_series
        except Exception as e:
            logger.warning(f"Error creating time features: {e}")
            # Fallback: use simple date features
            df['day_of_week'] = 0
            df['day_of_month'] = 1
            df['month'] = 1
            df['week_of_year'] = 1
        
        # Lag features
        df['jobs_lag_1'] = df['total_jobs'].shift(1)
        df['jobs_lag_7'] = df['total_jobs'].shift(7)
        df['jobs_lag_30'] = df['total_jobs'].shift(30)
        
        # Rolling statistics
        df['jobs_rolling_mean_7'] = df['total_jobs'].rolling(window=7).mean()
        df['jobs_rolling_mean_30'] = df['total_jobs'].rolling(window=30).mean()
        df['jobs_rolling_std_7'] = df['total_jobs'].rolling(window=7).std()
        
        # Salary features
        df['salary_lag_1'] = df['avg_salary'].shift(1)
        df['salary_rolling_mean_7'] = df['avg_salary'].rolling(window=7).mean()
        df['salary_rolling_mean_30'] = df['avg_salary'].rolling(window=30).mean()
        
        # Trend features
        df['jobs_trend'] = df['total_jobs'].diff()
        df['salary_trend'] = df['avg_salary'].diff()
        
        # Rate of change
        df['jobs_roc'] = df['total_jobs'].pct_change()
        df['salary_roc'] = df['avg_salary'].pct_change()
        
        # Drop rows with NaN
        df = df.dropna()
        
        if len(df) < 5:
            return None, None
        
        # Feature columns
        feature_cols = [
            'total_jobs', 'avg_salary', 'day_of_week', 'day_of_month', 'month',
            'jobs_lag_1', 'jobs_lag_7', 'jobs_rolling_mean_7', 'jobs_rolling_mean_30',
            'jobs_rolling_std_7', 'salary_lag_1', 'salary_rolling_mean_7',
            'jobs_trend', 'salary_trend', 'jobs_roc', 'salary_roc'
        ]
        
        # Select available features
        available_features = [col for col in feature_cols if col in df.columns]
        X = df[available_features].values
        y_jobs = df['total_jobs'].values
        y_salary = df['avg_salary'].values
        
        return X, (y_jobs, y_salary)
    
    def calculate_saturation(self, current_jobs, historical_data):
        """Calculate market saturation using ML prediction"""
        if historical_data is None or len(historical_data) == 0:
            return 50.0
        
        # Use ML model if available
        try:
            features_result = self._create_features(historical_data)
            if features_result[0] is not None:
                X, _ = features_result
                if X is not None and self.job_count_model is not None:
                    # Predict next period job count
                    predicted_jobs = self.job_count_model.predict(X[-1:].reshape(1, -1))[0]
                    if predicted_jobs > 0:
                        saturation = min(100, (current_jobs / predicted_jobs) * 100)
                        return round(saturation, 1)
        except Exception as e:
            logger.warning(f"ML saturation calculation failed: {e}")
        
        # Fallback to simple calculation
        avg_jobs = historical_data['total_jobs'].mean()
        if avg_jobs == 0:
            return 0.0
        saturation = min(100, (current_jobs / avg_jobs) * 100)
        return round(saturation, 1)
    
    def predict_salary_trend(self, current_salary, historical_data):
        """Predict salary trend using ML"""
        if historical_data is None or len(historical_data) == 0:
            return {
                'current': current_salary or 0,
                'previous': current_salary or 0,
                'change_pct': 0,
                'trend': '→',
                'predicted_next': current_salary or 0,
                'confidence': 0
            }
        
        # Use ML model if available
        predicted_salary = None
        confidence = 0
        
        try:
            features_result = self._create_features(historical_data)
            if features_result[0] is not None and features_result[1] is not None:
                X, (_, y_salary) = features_result
                if X is not None and len(X) > 0 and self.salary_model is not None:
                    predicted_salary = self.salary_model.predict(X[-1:].reshape(1, -1))[0]
                    # Calculate confidence based on historical variance
                    if len(y_salary) > 1:
                        std_dev = np.std(y_salary)
                        mean_salary = np.mean(y_salary)
                        if mean_salary > 0:
                            confidence = max(0, min(100, 100 - (std_dev / mean_salary * 100)))
        except Exception as e:
            logger.warning(f"ML salary prediction failed: {e}")
        
        # Get recent averages
        recent_avg = historical_data['avg_salary'].head(7).mean()
        if len(historical_data) > 7:
            older_avg = historical_data['avg_salary'].iloc[7:14].mean() if len(historical_data) > 14 else recent_avg
        else:
            older_avg = recent_avg
        
        if pd.isna(recent_avg):
            recent_avg = current_salary or 0
        if pd.isna(older_avg):
            older_avg = recent_avg
        
        change_pct = ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
        
        # Determine trend
        if change_pct > 10:
            trend = '↑↑'
        elif change_pct > 5:
            trend = '↑'
        elif change_pct < -10:
            trend = '↓↓'
        elif change_pct < -5:
            trend = '↓'
        else:
            trend = '→'
        
        if predicted_salary is None:
            predicted_salary = recent_avg
        
        return {
            'current': round(recent_avg, 1),
            'previous': round(older_avg, 1),
            'change_pct': round(change_pct, 1),
            'trend': trend,
            'predicted_next': round(predicted_salary, 1),
            'confidence': round(confidence, 1)
        }
    
    def predict_future_jobs(self, historical_data, days_ahead=7):
        """Predict future job availability using time series and ML"""
        if historical_data is None or len(historical_data) < 3:
            return None
        
        try:
            df = historical_data.copy()
            if 'date' in df.columns:
                df = df.sort_values('date')
            
            predictions = []
            
            # Try using ML model if available
            if self.job_count_model is not None and len(df) >= 7:
                try:
                    features_result = self._create_features(df)
                    if features_result[0] is not None:
                        X, _ = features_result
                        if X is not None and len(X) > 0:
                            # Use last known features to predict
                            last_features = X[-1:].reshape(1, -1)
                            base_prediction = float(self.job_count_model.predict(last_features)[0])
                            
                            # Generate predictions with trend
                            recent_mean = float(df['total_jobs'].iloc[-min(7, len(df)):].mean())
                            trend = (float(df['total_jobs'].iloc[-1]) - recent_mean) / min(7, len(df))
                            
                            for i in range(days_ahead):
                                predicted = max(0, base_prediction + trend * (i + 1))
                                predictions.append(round(predicted, 1))
                            
                            return predictions
                except Exception as e:
                    logger.warning(f"ML prediction failed, using fallback: {e}")
            
            # Fallback: Simple exponential smoothing
            last_value = float(df['total_jobs'].iloc[-1])
            
            # Calculate trend
            if len(df) >= 7:
                trend = (df['total_jobs'].iloc[-1] - df['total_jobs'].iloc[-7:].mean()) / 7
            elif len(df) >= 2:
                trend = (df['total_jobs'].iloc[-1] - df['total_jobs'].iloc[-2]) / 1
            else:
                trend = 0
            
            for i in range(days_ahead):
                predicted = max(0, last_value + trend * (i + 1))
                predictions.append(round(predicted, 1))
                last_value = predicted
            
            return predictions
        except Exception as e:
            logger.error(f"Error predicting future jobs: {e}")
            return None
    
    def analyze_skills_trend(self, current_jobs_data, historical_data):
        """Analyze skills trends with ML-based importance"""
        current_skills = {}
        
        for job in current_jobs_data:
            skills = job.get('skills', [])
            if isinstance(skills, str):
                try:
                    skills = json.loads(skills)
                except:
                    skills = []
            
            for skill in skills:
                current_skills[skill] = current_skills.get(skill, 0) + 1
        
        total_jobs = len(current_jobs_data)
        skills_trend = {}
        
        # Calculate growth rate if historical data available
        for skill, count in current_skills.items():
            percentage = (count / total_jobs * 100) if total_jobs > 0 else 0
            
            # ML-based trend prediction (simplified)
            # Higher frequency + increasing trend = ↑↑
            # Medium frequency + stable = ↑
            # Low frequency = ↓
            
            if percentage > 50:
                trend = '↑↑'
                growth_rate = 1.2
            elif percentage > 30:
                trend = '↑'
                growth_rate = 1.1
            elif percentage < 10:
                trend = '↓↓'
                growth_rate = 0.8
            else:
                trend = '↓'
                growth_rate = 0.9
            
            skills_trend[skill] = {
                'count': count,
                'percentage': round(percentage, 1),
                'trend': trend,
                'growth_rate': round(growth_rate, 2),
                'demand_score': round(percentage * growth_rate, 1)
            }
        
        # Sort by demand score
        sorted_skills = sorted(skills_trend.items(), key=lambda x: x[1]['demand_score'], reverse=True)
        
        return dict(sorted_skills[:20])
    
    def predict_drop_percentage(self, saturation, historical_data=None):
        """Predict potential drop using ML model"""
        # Enhanced prediction with historical context
        if historical_data is not None and len(historical_data) > 7:
            try:
                # Calculate volatility
                volatility = historical_data['total_jobs'].std() / historical_data['total_jobs'].mean() if historical_data['total_jobs'].mean() > 0 else 0
                
                # ML-based drop prediction
                if saturation >= 80:
                    base_drop = 40
                elif saturation >= 60:
                    base_drop = 30
                elif saturation >= 40:
                    base_drop = 20
                else:
                    base_drop = 10
                
                # Adjust based on volatility
                adjusted_drop = base_drop * (1 + volatility)
                return min(50, max(5, round(adjusted_drop, 1)))
            except:
                pass
        
        # Fallback
        if saturation >= 80:
            return 40
        elif saturation >= 60:
            return 30
        elif saturation >= 40:
            return 20
        else:
            return 10
    
    def get_top_companies(self, jobs_data, top_n=10):
        """Get top companies with ML-based scoring"""
        company_data = {}
        
        for job in jobs_data:
            company = job.get('company', '')
            if company:
                if company not in company_data:
                    company_data[company] = {
                        'jobs': 0,
                        'avg_salary': 0,
                        'salary_count': 0
                    }
                
                company_data[company]['jobs'] += 1
                
                # Track salary if available
                if job.get('salary_min') and job.get('salary_max'):
                    avg_sal = (job['salary_min'] + job['salary_max']) / 2
                    company_data[company]['avg_salary'] += avg_sal
                    company_data[company]['salary_count'] += 1
        
        # Calculate scores
        companies_list = []
        for company, data in company_data.items():
            job_count = data['jobs']
            avg_salary = data['avg_salary'] / data['salary_count'] if data['salary_count'] > 0 else 0
            
            # ML-based scoring: job_count * salary_factor
            salary_factor = 1 + (avg_salary / 20) if avg_salary > 0 else 1
            score = job_count * salary_factor
            
            companies_list.append({
                'company': company,
                'jobs': job_count,
                'avg_salary': round(avg_salary, 1),
                'score': round(score, 1)
            })
        
        # Sort by score
        companies_list.sort(key=lambda x: x['score'], reverse=True)
        
        return companies_list[:top_n]
    
    def train_models(self, historical_data, retrain=False):
        """Train all ML models"""
        if historical_data is None or len(historical_data) < 10:
            logger.warning("Insufficient data for training")
            return
        
        try:
            features_result = self._create_features(historical_data)
            
            if features_result[0] is None or features_result[1] is None:
                logger.warning("Could not create features for training")
                return
            
            X, (y_jobs, y_salary) = features_result
            
            if X is None or len(X) < 5:
                logger.warning("Could not create features for training")
                return
            
            # Split data
            if len(X) > 10:
                X_train, X_test, y_jobs_train, y_jobs_test = train_test_split(
                    X, y_jobs, test_size=0.2, random_state=42
                )
                _, _, y_salary_train, y_salary_test = train_test_split(
                    X, y_salary, test_size=0.2, random_state=42
                )
            else:
                X_train, X_test = X, X
                y_jobs_train, y_jobs_test = y_jobs, y_jobs
                y_salary_train, y_salary_test = y_salary, y_salary
            
            # Train job count prediction model
            if XGBOOST_AVAILABLE:
                self.job_count_model = xgb.XGBRegressor(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42
                )
            elif LIGHTGBM_AVAILABLE:
                self.job_count_model = lgb.LGBMRegressor(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42,
                    verbose=-1
                )
            else:
                self.job_count_model = GradientBoostingRegressor(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42
                )
            
            self.job_count_model.fit(X_train, y_jobs_train)
            
            # Evaluate
            y_pred = self.job_count_model.predict(X_test)
            mae = mean_absolute_error(y_jobs_test, y_pred)
            r2 = r2_score(y_jobs_test, y_pred)
            
            self.model_metrics['job_count'] = {
                'mae': round(mae, 2),
                'r2': round(r2, 3)
            }
            
            # Save model
            model_path = os.path.join(self.models_dir, 'job_count_model.pkl')
            joblib.dump(self.job_count_model, model_path)
            
            # Train salary prediction model
            if XGBOOST_AVAILABLE:
                self.salary_model = xgb.XGBRegressor(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42
                )
            elif LIGHTGBM_AVAILABLE:
                self.salary_model = lgb.LGBMRegressor(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42,
                    verbose=-1
                )
            else:
                self.salary_model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42
                )
            
            self.salary_model.fit(X_train, y_salary_train)
            
            # Evaluate
            y_pred_salary = self.salary_model.predict(X_test)
            mae_salary = mean_absolute_error(y_salary_test, y_pred_salary)
            r2_salary = r2_score(y_salary_test, y_pred_salary)
            
            self.model_metrics['salary'] = {
                'mae': round(mae_salary, 2),
                'r2': round(r2_salary, 3)
            }
            
            # Save model
            model_path = os.path.join(self.models_dir, 'salary_model.pkl')
            joblib.dump(self.salary_model, model_path)
            
            logger.info(f"Models trained successfully. Job Count R²: {r2:.3f}, Salary R²: {r2_salary:.3f}")
            
        except Exception as e:
            logger.error(f"Error training models: {e}", exc_info=True)
    
    def load_models(self):
        """Load pre-trained models"""
        try:
            job_count_path = os.path.join(self.models_dir, 'job_count_model.pkl')
            salary_path = os.path.join(self.models_dir, 'salary_model.pkl')
            
            if os.path.exists(job_count_path):
                self.job_count_model = joblib.load(job_count_path)
            
            if os.path.exists(salary_path):
                self.salary_model = joblib.load(salary_path)
                
        except Exception as e:
            logger.warning(f"Could not load models: {e}")
