# ml_model.py - Machine learning model for sales prediction
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import logging
from typing import Dict, Any, Tuple
from config import MODEL_CONFIG
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class SalesPredictor:
    """Advanced sales prediction model with ensemble methods"""
    
    def __init__(self):
        self.customers_model = None
        self.revenue_model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = None
        self.model_metrics = {}
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Prepare features for training"""
        data = df.copy()
        
        # Convert date to datetime
        data['sale_date'] = pd.to_datetime(data['sale_date'])
        
        # Extract advanced date features
        data['month'] = data['sale_date'].dt.month
        data['day_of_month'] = data['sale_date'].dt.day
        data['week_of_year'] = data['sale_date'].dt.isocalendar().week
        data['quarter'] = data['sale_date'].dt.quarter
        data['is_month_end'] = data['sale_date'].dt.is_month_end.astype(int)
        data['is_month_start'] = data['sale_date'].dt.is_month_start.astype(int)
        
        # Cyclical encoding for hour
        data['hour_sin'] = np.sin(2 * np.pi * data['sale_hour'] / 24)
        data['hour_cos'] = np.cos(2 * np.pi * data['sale_hour'] / 24)
        
        # Cyclical encoding for day of week
        data['dow_sin'] = np.sin(2 * np.pi * data['day_of_week'] / 7)
        data['dow_cos'] = np.cos(2 * np.pi * data['day_of_week'] / 7)
        
        # Encode categorical variables
        categorical_cols = ['weather_condition', 'drink_category', 'payment_method']
        for col in categorical_cols:
            le = LabelEncoder()
            data[col] = le.fit_transform(data[col].astype(str))
            self.label_encoders[col] = le
        
        # Select features
        self.feature_columns = [
            'sale_hour', 'day_of_week', 'is_weekend', 'temperature',
            'weather_condition', 'is_promotion', 'month', 'day_of_month',
            'week_of_year', 'quarter', 'is_month_end', 'is_month_start',
            'hour_sin', 'hour_cos', 'dow_sin', 'dow_cos',
            'drink_category', 'payment_method'
        ]
        
        # Ensure all features exist
        for col in self.feature_columns:
            if col not in data.columns:
                data[col] = 0
        
        X = data[self.feature_columns].values
        y_customers = data['customer_count'].values
        y_revenue = data['total_revenue'].values
        
        return X, y_customers, y_revenue
    
    def train(self, df: pd.DataFrame) -> Dict[str, float]:
        """Train models with cross-validation"""
        logger.info("Starting model training...")
        
        # Prepare features
        X, y_customers, y_revenue = self.prepare_features(df)
        
        # Split data
        X_train, X_test, yc_train, yc_test = train_test_split(
            X, y_customers, test_size=MODEL_CONFIG['test_size'], 
            random_state=MODEL_CONFIG['random_state']
        )
        _, _, yr_train, yr_test = train_test_split(
            X, y_revenue, test_size=MODEL_CONFIG['test_size'], 
            random_state=MODEL_CONFIG['random_state']
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train customers model
        logger.info("Training customer count prediction model...")
        self.customers_model = RandomForestRegressor(
            n_estimators=MODEL_CONFIG['n_estimators'],
            max_depth=MODEL_CONFIG['max_depth'],
            random_state=MODEL_CONFIG['random_state'],
            n_jobs=-1
        )
        self.customers_model.fit(X_train_scaled, yc_train)
        
        # Train revenue model
        logger.info("Training revenue prediction model...")
        self.revenue_model = GradientBoostingRegressor(
            n_estimators=MODEL_CONFIG['n_estimators'],
            max_depth=MODEL_CONFIG['max_depth'],
            random_state=MODEL_CONFIG['random_state']
        )
        self.revenue_model.fit(X_train_scaled, yr_train)
        
        # Evaluate models
        customers_pred = self.customers_model.predict(X_test_scaled)
        revenue_pred = self.revenue_model.predict(X_test_scaled)
        
        # Calculate metrics
        self.model_metrics = {
            'customers_mae': mean_absolute_error(yc_test, customers_pred),
            'customers_rmse': np.sqrt(mean_squared_error(yc_test, customers_pred)),
            'customers_r2': r2_score(yc_test, customers_pred),
            'revenue_mae': mean_absolute_error(yr_test, revenue_pred),
            'revenue_rmse': np.sqrt(mean_squared_error(yr_test, revenue_pred)),
            'revenue_r2': r2_score(yr_test, revenue_pred)
        }
        
        logger.info(f"Model Metrics: {self.model_metrics}")
        
        # Cross-validation
        cv_scores = cross_val_score(self.customers_model, X_train_scaled, yc_train, cv=5)
        self.model_metrics['cv_mean'] = cv_scores.mean()
        self.model_metrics['cv_std'] = cv_scores.std()
        
        return self.model_metrics
    
    def predict(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make prediction for single input"""
        if self.customers_model is None:
            raise ValueError("Model not trained yet!")
        
        # Prepare input features
        features = self._prepare_input_features(input_data)
        
        # Scale features
        features_scaled = self.scaler.transform(features.reshape(1, -1))
        
        # Make predictions
        predicted_customers = int(self.customers_model.predict(features_scaled)[0])
        predicted_revenue = float(self.revenue_model.predict(features_scaled)[0])
        
        # Ensure non-negative
        predicted_customers = max(0, predicted_customers)
        predicted_revenue = max(0, predicted_revenue)
        
        return {
            'predicted_customers': predicted_customers,
            'predicted_revenue': round(predicted_revenue, 2),
            'confidence_score': self.model_metrics.get('customers_r2', 0.7)
        }
    
    def _prepare_input_features(self, input_data: Dict) -> np.ndarray:
        """Prepare feature array for prediction"""
        # Create feature dictionary with default values
        features = {col: 0 for col in self.feature_columns}
        
        # Map input data to features
        feature_mapping = {
            'sale_hour': 'hour',
            'day_of_week': 'day_of_week',
            'is_weekend': 'is_weekend',
            'temperature': 'temperature',
            'weather_condition': 'weather_condition',
            'is_promotion': 'promotion',
            'drink_category': 'drink_category',
            'payment_method': 'payment_method'
        }
        
        for feat_col, input_key in feature_mapping.items():
            if input_key in input_data:
                features[feat_col] = input_data[input_key]
        
        # Encode categorical variables
        for col in ['weather_condition', 'drink_category', 'payment_method']:
            if col in self.label_encoders and features[col] != 0:
                features[col] = self.label_encoders[col].transform([features[col]])[0]
        
        # Add derived features
        from datetime import datetime
        now = datetime.now()
        features['month'] = now.month
        features['day_of_month'] = now.day
        features['week_of_year'] = now.isocalendar().week
        features['quarter'] = (now.month - 1) // 3 + 1
        features['is_month_end'] = 1 if now.day == 28 else 0  # Approximate
        features['is_month_start'] = 1 if now.day == 1 else 0
        
        # Cyclical features
        hour = features['sale_hour']
        features['hour_sin'] = np.sin(2 * np.pi * hour / 24)
        features['hour_cos'] = np.cos(2 * np.pi * hour / 24)
        
        dow = features['day_of_week']
        features['dow_sin'] = np.sin(2 * np.pi * dow / 7)
        features['dow_cos'] = np.cos(2 * np.pi * dow / 7)
        
        # Return as array in correct order
        return np.array([features[col] for col in self.feature_columns])
    
    def save_models(self, path: str = 'models/'):
        """Save trained models"""
        import os
        os.makedirs(path, exist_ok=True)
        
        joblib.dump(self.customers_model, f'{path}/customers_model.pkl')
        joblib.dump(self.revenue_model, f'{path}/revenue_model.pkl')
        joblib.dump(self.scaler, f'{path}/scaler.pkl')
        joblib.dump(self.label_encoders, f'{path}/label_encoders.pkl')
        joblib.dump(self.feature_columns, f'{path}/feature_columns.pkl')
        joblib.dump(self.model_metrics, f'{path}/model_metrics.pkl')
        
        logger.info(f"Models saved to {path}")
    
    def load_models(self, path: str = 'models/'):
        """Load trained models"""
        self.customers_model = joblib.load(f'{path}/customers_model.pkl')
        self.revenue_model = joblib.load(f'{path}/revenue_model.pkl')
        self.scaler = joblib.load(f'{path}/scaler.pkl')
        self.label_encoders = joblib.load(f'{path}/label_encoders.pkl')
        self.feature_columns = joblib.load(f'{path}/feature_columns.pkl')
        self.model_metrics = joblib.load(f'{path}/model_metrics.pkl')
        
        logger.info(f"Models loaded from {path}")