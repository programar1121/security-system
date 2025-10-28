# src/config.py
import os
from dataclasses import dataclass

@dataclass
class SecurityConfig:
    # LSTM Model Paths
    MODEL_PATH = 'models/ids_autoencoder.h5'
    SCALER_PATH = 'models/ids_scaler.pkl'
    
    # Detection Parameters
    SEQUENCE_LENGTH = 10
    ANOMALY_THRESHOLD = 0.01
    CONFIDENCE_LEVEL = 0.85
    
    # Dashboard Settings
    DASHBOARD_PORT = 8000
    UPDATE_INTERVAL = 5  # seconds
    
    # Alert Settings
    ALERT_CHANNELS = ['console', 'dashboard']

config = SecurityConfig()