# config.py - Configuration management for IBM DB2 connection
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# IBM DB2 Configuration
DB2_CONFIG = {
    'database': os.getenv('DB2_DATABASE', 'BLUDB'),
    'hostname': os.getenv('DB2_HOSTNAME', 'your-hostname.databases.appdomain.cloud'),
    'port': int(os.getenv('DB2_PORT', '50000')),
    'protocol': 'TCPIP',
    'uid': os.getenv('DB2_UID', 'your-username'),
    'pwd': os.getenv('DB2_PWD', 'your-password'),
    'security': os.getenv('DB2_SECURITY', 'SSL')
}

# Application Configuration
APP_CONFIG = {
    'app_name': 'Coffee Shop Sales Prediction System',
    'app_version': '2.0.0',
    'company_name': 'Coffee Analytics Pro',
    'window_size': '1400x900',
    'theme': 'dark'  # 'dark' or 'light'
}

# Model Configuration
MODEL_CONFIG = {
    'test_size': 0.2,
    'random_state': 42,
    'n_estimators': 150,
    'max_depth': 15
}

# Data Generation Configuration
DATA_CONFIG = {
    'num_records': 10000,
    'start_date': '2021-01-01',
    'end_date': '2023-12-31'
}