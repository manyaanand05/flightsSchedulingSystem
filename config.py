"""
Configuration file for Flight Scheduling Analysis System
Centralizes all system settings and parameters
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Data configuration
DATA_CONFIG = {
    'sample_data_file': 'sample_flight_data.xlsx',
    'upload_directory': 'uploads/',
    'reports_directory': 'reports/',
    'models_directory': 'models/',
    'supported_formats': ['.xlsx', '.csv', '.xls']
}

# ML Model configuration
ML_CONFIG = {
    'test_size': 0.2,
    'random_state': 42,
    'cross_validation_folds': 5,
    'models': {
        'random_forest': {
            'n_estimators': 100,
            'max_depth': None,
            'min_samples_split': 2
        },
        'gradient_boosting': {
            'n_estimators': 100,
            'learning_rate': 0.1,
            'max_depth': 3
        },
        'linear_regression': {
            'fit_intercept': True,
            'normalize': False
        }
    }
}

# Dashboard configuration
DASHBOARD_CONFIG = {
    'title': 'Flight Scheduling Analysis Dashboard',
    'theme': 'bootstrap',
    'refresh_interval': 30000,  # 30 seconds
    'chart_height': 300,
    'max_display_flights': 100
}

# API configuration
API_CONFIG = {
    'title': 'Flight Scheduling Analysis System',
    'description': 'AI-powered flight scheduling optimization for busy airports',
    'version': '1.0.0',
    'docs_url': '/docs',
    'redoc_url': '/redoc',
    'openapi_url': '/openapi.json'
}

# Server configuration
SERVER_CONFIG = {
    'host': '0.0.0.0',
    'port': 8000,
    'reload': True,
    'log_level': 'info'
}

# NLP configuration
NLP_CONFIG = {
    'supported_queries': [
        'peak_hours',
        'delays',
        'optimal_times',
        'runway_analysis',
        'cascading_effects',
        'airline_performance',
        'airport_comparison',
        'schedule_optimization'
    ],
    'response_templates': {
        'peak_hours': 'Based on the data, the busiest hours are: {details}',
        'delays': 'Delay analysis shows: {details}',
        'optimal_times': 'Optimal scheduling windows are: {details}',
        'runway_analysis': 'Runway performance analysis: {details}'
    }
}

# Flight data configuration
FLIGHT_CONFIG = {
    'airports': ['BOM', 'DEL', 'BLR', 'HYD', 'MAA', 'CCU', 'COK', 'GOI'],
    'airlines': ['Air India', 'IndiGo', 'SpiceJet', 'Vistara', 'GoAir', 'AirAsia India'],
    'aircraft_types': ['A320', 'A321', 'B737', 'B787', 'A350', 'ATR72'],
    'peak_hours': [6, 7, 8, 18, 19, 20],
    'night_hours': [0, 1, 2, 3, 4, 5],
    'delay_categories': {
        'on_time': 0,
        'minor': 15,
        'moderate': 60,
        'major': 120,
        'severe': float('inf')
    }
}

# Analysis configuration
ANALYSIS_CONFIG = {
    'delay_analysis': {
        'min_delay_threshold': 0,
        'cascading_threshold': 3,  # Minimum flights for cascading effect
        'peak_hour_threshold': 1.5  # Multiplier for peak hour identification
    },
    'runway_analysis': {
        'efficiency_weight': 0.6,
        'capacity_weight': 0.4
    },
    'optimization': {
        'time_window': 3,  # Hours before/after to test
        'improvement_threshold': 5.0  # Minimum improvement percentage
    }
}

# Export configuration
EXPORT_CONFIG = {
    'excel_sheets': [
        'Flight_Data',
        'Summary_Statistics',
        'Delay_Analysis',
        'Peak_Hours',
        'Runway_Analysis',
        'Optimal_Scheduling'
    ],
    'json_indent': 2,
    'csv_encoding': 'utf-8'
}

# Logging configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'flight_system.log',
    'max_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

# Feature flags
FEATURES = {
    'enable_ml_training': True,
    'enable_real_time_updates': True,
    'enable_data_export': True,
    'enable_nlp_queries': True,
    'enable_schedule_optimization': True,
    'enable_cascading_analysis': True
}

# Performance configuration
PERFORMANCE_CONFIG = {
    'max_data_rows': 10000,
    'cache_timeout': 300,  # 5 minutes
    'batch_size': 1000,
    'parallel_processing': True
}

# Security configuration
SECURITY_CONFIG = {
    'cors_origins': ['*'],
    'cors_credentials': True,
    'cors_methods': ['*'],
    'cors_headers': ['*'],
    'rate_limit': 100,  # requests per minute
    'api_key_required': False
}

def get_config():
    """Get complete configuration dictionary"""
    return {
        'data': DATA_CONFIG,
        'ml': ML_CONFIG,
        'dashboard': DASHBOARD_CONFIG,
        'api': API_CONFIG,
        'server': SERVER_CONFIG,
        'nlp': NLP_CONFIG,
        'flight': FLIGHT_CONFIG,
        'analysis': ANALYSIS_CONFIG,
        'export': EXPORT_CONFIG,
        'logging': LOGGING_CONFIG,
        'features': FEATURES,
        'performance': PERFORMANCE_CONFIG,
        'security': SECURITY_CONFIG
    }

def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Check directories
    for dir_name, dir_path in DATA_CONFIG.items():
        if 'directory' in dir_name:
            full_path = BASE_DIR / dir_path
            if not full_path.exists():
                try:
                    full_path.mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    errors.append(f"Cannot create directory {dir_path}: {e}")
    
    # Check ML configuration
    if ML_CONFIG['test_size'] <= 0 or ML_CONFIG['test_size'] >= 1:
        errors.append("ML test_size must be between 0 and 1")
    
    if ML_CONFIG['cross_validation_folds'] < 2:
        errors.append("Cross-validation folds must be at least 2")
    
    # Check server configuration
    if SERVER_CONFIG['port'] < 1 or SERVER_CONFIG['port'] > 65535:
        errors.append("Server port must be between 1 and 65535")
    
    return errors

def update_config(key_path, value):
    """Update configuration value dynamically"""
    keys = key_path.split('.')
    config = globals()[keys[0].upper() + '_CONFIG']
    
    for key in keys[1:-1]:
        config = config[key]
    
    config[keys[-1]] = value

if __name__ == "__main__":
    # Validate configuration
    errors = validate_config()
    if errors:
        print("Configuration validation errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("✅ Configuration validation passed")
    
    # Print configuration summary
    config = get_config()
    print(f"\n📋 Configuration Summary:")
    print(f"  - Data directory: {config['data']['upload_directory']}")
    print(f"  - ML models: {len(config['ml']['models'])} algorithms")
    print(f"  - Server: {config['server']['host']}:{config['server']['port']}")
    print(f"  - Features enabled: {sum(config['features'].values())}/{len(config['features'])}")
