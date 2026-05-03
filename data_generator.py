# data_generator.py - Generate synthetic sales data
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class SalesDataGenerator:
    """Generate synthetic coffee shop sales data"""
    
    def __init__(self):
        self.weather_conditions = ['Sunny', 'Cloudy', 'Rainy', 'Snowy', 'Foggy']
        self.weather_multiplier = {
            'Sunny': 1.2, 'Cloudy': 1.0, 'Rainy': 0.8, 
            'Snowy': 0.6, 'Foggy': 0.7
        }
        
        self.drink_categories = [
            'Espresso', 'Latte', 'Cappuccino', 'Americano', 
            'Mocha', 'Tea', 'Hot Chocolate', 'Iced Coffee'
        ]
        
        self.drink_popularity = {
            'Espresso': 0.15, 'Latte': 0.20, 'Cappuccino': 0.15,
            'Americano': 0.10, 'Mocha': 0.10, 'Tea': 0.15,
            'Hot Chocolate': 0.08, 'Iced Coffee': 0.07
        }
        
        self.payment_methods = ['Cash', 'Credit Card', 'Debit Card', 'Mobile Payment']
        self.payment_popularity = [0.15, 0.40, 0.30, 0.15]
    
    def generate_data(self, num_records: int = 10000, 
                     start_date: str = '2021-01-01',
                     end_date: str = '2023-12-31') -> pd.DataFrame:
        """Generate synthetic sales data"""
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        date_range = (end - start).days
        
        data = []
        
        for _ in range(num_records):
            # Generate date and time
            random_days = random.randint(0, date_range)
            current_date = start + timedelta(days=random_days)
            hour = random.randint(6, 22)  # 6 AM to 10 PM
            
            # Day features
            day_of_week = current_date.weekday()
            is_weekend = 1 if day_of_week >= 5 else 0
            is_holiday = self._is_holiday(current_date)
            
            # Time-based coefficients
            hour_coeff = self._get_hour_coefficient(hour)
            weekend_coeff = 1.3 if is_weekend else 1.0
            holiday_coeff = 1.4 if is_holiday else 1.0
            
            # Weather and temperature
            weather = random.choice(self.weather_conditions)
            weather_coeff = self.weather_multiplier[weather]
            temperature = self._generate_temperature(current_date.month, weather)
            
            # Promotion effect
            is_promotion = random.choice([0, 1])
            promotion_coeff = 1.4 if is_promotion else 1.0
            
            # Calculate customers
            base_customers = np.random.poisson(lam=12)
            customers = int(base_customers * hour_coeff * weekend_coeff * 
                           holiday_coeff * weather_coeff * promotion_coeff)
            customers = max(0, min(customers, 100))  # Cap at 100
            
            # Calculate revenue
            avg_spend = np.random.normal(loc=4.5, scale=1.2)
            revenue = round(customers * avg_spend * (1.2 if is_promotion else 1.0), 2)
            
            # Choose drink category
            drink_category = self._select_drink_category(temperature, hour)
            
            # Payment method
            payment_method = random.choices(
                self.payment_methods, 
                weights=self.payment_popularity
            )[0]
            
            data.append({
                'sale_date': current_date.strftime('%Y-%m-%d'),
                'sale_hour': hour,
                'day_of_week': day_of_week,
                'is_weekend': is_weekend,
                'temperature': round(temperature, 1),
                'weather_condition': weather,
                'is_promotion': is_promotion,
                'customer_count': customers,
                'total_revenue': revenue,
                'drink_category': drink_category,
                'payment_method': payment_method
            })
        
        df = pd.DataFrame(data)
        logger.info(f"Generated {len(df)} sales records")
        
        # Add summary statistics
        logger.info(f"Date range: {df['sale_date'].min()} to {df['sale_date'].max()}")
        logger.info(f"Total revenue: ${df['total_revenue'].sum():,.2f}")
        
        return df
    
    def _get_hour_coefficient(self, hour: int) -> float:
        """Get coefficient based on hour of day"""
        if hour in [7, 8, 9]:  # Morning rush
            return 1.6
        elif hour in [12, 13, 14]:  # Lunch time
            return 1.4
        elif hour in [15, 16, 17]:  # Afternoon
            return 1.1
        elif hour in [18, 19, 20]:  # Evening
            return 0.9
        else:
            return 0.6
    
    def _generate_temperature(self, month: int, weather: str) -> float:
        """Generate realistic temperature based on month and weather"""
        if month in [12, 1, 2]:  # Winter
            base_temp = random.uniform(-5, 5)
        elif month in [3, 4, 5]:  # Spring
            base_temp = random.uniform(5, 15)
        elif month in [6, 7, 8]:  # Summer
            base_temp = random.uniform(20, 35)
        else:  # Fall
            base_temp = random.uniform(10, 20)
        
        # Adjust for weather
        weather_adjust = {
            'Sunny': 2, 'Cloudy': 0, 'Rainy': -2, 'Snowy': -5, 'Foggy': -1
        }
        
        return base_temp + weather_adjust.get(weather, 0)
    
    def _select_drink_category(self, temperature: float, hour: int) -> str:
        """Select drink category based on temperature and time"""
        if temperature > 25:  # Hot weather
            return random.choices(
                ['Iced Coffee', 'Cold Brew', 'Smoothie'],
                weights=[0.5, 0.3, 0.2]
            )[0]
        elif temperature < 10:  # Cold weather
            return random.choices(
                ['Latte', 'Hot Chocolate', 'Cappuccino', 'Tea'],
                weights=[0.3, 0.3, 0.2, 0.2]
            )[0]
        elif hour in [7, 8, 9]:  # Morning
            return random.choices(
                ['Espresso', 'Americano', 'Latte'],
                weights=[0.4, 0.3, 0.3]
            )[0]
        else:
            return random.choices(
                list(self.drink_popularity.keys()),
                weights=list(self.drink_popularity.values())
            )[0]
    
    def _is_holiday(self, date: datetime) -> bool:
        """Check if date is a holiday (simplified)"""
        # Major holidays
        month, day = date.month, date.day
        holidays = [
            (1, 1),   # New Year
            (12, 25), # Christmas
            (7, 4),   # Independence Day
            (11, 25), # Thanksgiving (approx)
        ]
        return (month, day) in holidays

# Test generator
if __name__ == "__main__":
    generator = SalesDataGenerator()
    df = generator.generate_data(1000)
    print(df.head())
    print(f"\nShape: {df.shape}")
    print(f"Revenue range: ${df['total_revenue'].min()} - ${df['total_revenue'].max()}")