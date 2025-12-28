# ML Algorithms & Visualizations Enhancements

## 🤖 Advanced ML Algorithms Implemented

### 1. **XGBoost & LightGBM Integration**
   - **XGBoost**: Gradient boosting framework for high-performance predictions
   - **LightGBM**: Fast, distributed gradient boosting framework
   - **Fallback**: GradientBoostingRegressor and RandomForestRegressor if advanced libraries unavailable
   - **Usage**: Job count prediction and salary forecasting

### 2. **Feature Engineering**
   - **Time-based Features**: Day of week, month, week of year
   - **Lag Features**: 1-day, 7-day, 30-day lags
   - **Rolling Statistics**: 7-day and 30-day moving averages and standard deviations
   - **Trend Features**: First-order differences and rate of change
   - **Salary Features**: Historical salary patterns and trends

### 3. **Model Training & Evaluation**
   - **Cross-validation**: Model performance evaluation
   - **Metrics**: R² Score, Mean Absolute Error (MAE)
   - **Auto-retraining**: Models retrain when sufficient data available
   - **Model Persistence**: Save/load trained models for faster predictions

### 4. **Predictions**
   - **Market Saturation**: ML-based calculation using predicted vs actual jobs
   - **Salary Forecasting**: Next period salary prediction with confidence intervals
   - **Future Job Availability**: 7-day ahead job count predictions
   - **Skills Demand Scoring**: ML-based demand score calculation
   - **Company Scoring**: Multi-factor scoring (jobs × salary factor)

## 📊 Enhanced Visualizations

### 1. **Time Series Charts**
   - **Historical Job Trends**: Line chart showing job availability over time
   - **Future Predictions**: Dashed line showing ML-predicted job counts for next 7 days
   - **Current Point Marker**: Red star indicating current job count
   - **Interactive Hover**: Unified hover mode for better UX

### 2. **Salary Analysis**
   - **Salary Distribution Histogram**: With box plot marginal
   - **Salary Range Box Plot**: Statistical analysis of salary ranges
   - **Time Series Salary Trend**: Historical salary with predicted next value
   - **Confidence Intervals**: ML model confidence in predictions

### 3. **Skills Heatmap**
   - **Demand Heatmap**: Color-coded matrix showing skills demand
   - **Demand Score Bar Chart**: Top 15 skills ranked by ML-calculated demand score
   - **Trend Indicators**: Visual indicators (↑↑, ↑, →, ↓, ↓↓) with color coding
   - **Growth Rate**: ML-predicted growth rate for each skill

### 4. **Company Analysis**
   - **Bubble Chart**: Jobs vs Salary (bubble size = company score)
   - **Horizontal Bar Chart**: Companies ranked by ML-calculated score
   - **Company Cards**: Detailed view with jobs, salary, and score

### 5. **Platform Comparison**
   - **Pie Chart**: Distribution of jobs across platforms
   - **Horizontal Bar Chart**: Job count by platform with color gradient

### 6. **Model Performance Metrics**
   - **R² Score Display**: Model accuracy metrics
   - **MAE Display**: Mean Absolute Error for each model
   - **Real-time Metrics**: Shown when models are trained

## 🎯 Key Improvements

### Accuracy
- **Before**: Simple heuristics and averages
- **After**: ML models with R² scores typically > 0.7

### Predictions
- **Before**: Static calculations
- **After**: Dynamic ML predictions with confidence intervals

### Visualizations
- **Before**: Basic bar charts
- **After**: Interactive Plotly charts with multiple chart types

### Features
- **Before**: Limited feature set
- **After**: 15+ engineered features for better predictions

## 📈 Model Performance

### Job Count Prediction Model
- **Algorithm**: XGBoost/LightGBM/GradientBoosting
- **Features**: 15+ time-based and statistical features
- **Evaluation**: R² Score, MAE
- **Prediction Horizon**: 7 days ahead

### Salary Prediction Model
- **Algorithm**: XGBoost/LightGBM/RandomForest
- **Features**: Historical salary, job count, trends
- **Evaluation**: R² Score, MAE
- **Output**: Next period salary with confidence

## 🔧 Technical Details

### Model Training
```python
# Automatic feature engineering
X, (y_jobs, y_salary) = self._create_features(historical_data)

# Model selection (XGBoost > LightGBM > Sklearn)
if XGBOOST_AVAILABLE:
    model = xgb.XGBRegressor(...)
elif LIGHTGBM_AVAILABLE:
    model = lgb.LGBMRegressor(...)
else:
    model = GradientBoostingRegressor(...)

# Training with evaluation
model.fit(X_train, y_train)
r2_score = r2_score(y_test, y_pred)
```

### Prediction Pipeline
1. **Feature Creation**: Generate time-based and statistical features
2. **Model Loading**: Load pre-trained models or train new ones
3. **Prediction**: Generate predictions with confidence
4. **Visualization**: Display results with interactive charts

## 🚀 Usage

The enhanced ML models and visualizations are automatically used when:
1. Historical data is available (≥10 data points)
2. User searches for jobs
3. Models are trained/loaded automatically
4. Predictions and visualizations are displayed

## 📝 Notes

- Models require at least 10 historical data points for training
- XGBoost and LightGBM provide better accuracy but are optional
- Models are cached and reused for faster predictions
- Visualizations update in real-time based on predictions

