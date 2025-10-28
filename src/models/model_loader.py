# model_loader.py - UPDATED FOR TF 2.20+ COMPATIBILITY
import joblib
import numpy as np
from tensorflow.keras.models import model_from_json, load_model
from tensorflow.keras.optimizers import Adam
import os

class ModelLoader:
    def __init__(self):
        self.lstm_model = None
        self.scaler = None
        self.threshold = None
        self.reliable_model = None
        self.is_loaded = False

    def load_models(self):
        """Load all security models"""
        print("🔧 Loading security models...")
        
        try:
            # METHOD 1: Try loading from architecture + weights (MOST RELIABLE)
            if os.path.exists('models/model_architecture.json') and os.path.exists('models/model_weights.weights.h5'):
                print("🔄 Loading from architecture + weights...")
                with open('models/model_architecture.json', 'r') as json_file:
                    model_json = json_file.read()
                self.lstm_model = model_from_json(model_json)
                self.lstm_model.load_weights('models/model_weights.weights.h5')
                self.lstm_model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
                print("✅ Loaded LSTM model from architecture + weights")
            
            # METHOD 2: Try loading legacy .h5 format
            elif os.path.exists('models/ids_autoencoder.h5'):
                print("🔄 Loading from legacy .h5 format...")
                self.lstm_model = load_model('models/ids_autoencoder.h5')
                print("✅ Loaded LSTM model from .h5 format")
            
            else:
                print("❌ No compatible LSTM model found")
                print("   Checked: model_architecture.json + model_weights.weights.h5")
                print("   Checked: ids_autoencoder.h5")
                return False
            
            # Load scaler
            if os.path.exists('models/ids_scaler.pkl'):
                self.scaler = joblib.load('models/ids_scaler.pkl')
                print(f"✅ Loaded scaler ({self.scaler.n_features_in_} features)")
            else:
                print("❌ Scaler not found")
                return False
            
            # Load threshold
            if os.path.exists('models/anomaly_threshold.pkl'):
                self.threshold = joblib.load('models/anomaly_threshold.pkl')
                print(f"✅ Loaded threshold: {self.threshold:.6f}")
            else:
                self.threshold = 0.1
                print("⚠️ Using default threshold")
            
            # Load reliable model (optional)
            if os.path.exists('models/reliable_model.pkl'):
                self.reliable_model = joblib.load('models/reliable_model.pkl')
                print("✅ Loaded reliable model")
            else:
                print("ℹ️ No reliable model found (optional)")
            
            self.is_loaded = True
            print("✅ All models loaded successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Model loading failed: {e}")
            self.is_loaded = False
            return False

    def is_anomalous(self, data):
        """Check if data is anomalous"""
        if not self.is_loaded or self.lstm_model is None:
            return False, 0.5
        
        try:
            # Get model input shape
            expected_timesteps = self.lstm_model.input_shape[1]
            expected_features = self.lstm_model.input_shape[2]
            
            # Reshape data to match model expectations
            if len(data.shape) == 1:
                # Single sample with features
                if len(data) == expected_features:
                    # Repeat the single sample to create a sequence
                    data = np.tile(data, (expected_timesteps, 1))
                    data = data.reshape(1, expected_timesteps, expected_features)
                else:
                    return False, 0.5
            elif len(data.shape) == 2:
                if data.shape[0] == expected_timesteps and data.shape[1] == expected_features:
                    # Perfect sequence
                    data = data.reshape(1, expected_timesteps, expected_features)
                elif data.shape[1] == expected_features:
                    # Multiple samples, need to create sequences
                    # For now, just use the first sample and repeat
                    sample = data[0]
                    repeated = np.tile(sample, (expected_timesteps, 1))
                    data = repeated.reshape(1, expected_timesteps, expected_features)
                else:
                    return False, 0.5
            
            # Ensure proper shape
            if (len(data.shape) != 3 or 
                data.shape[1] != expected_timesteps or 
                data.shape[2] != expected_features):
                print(f"❌ Shape mismatch: got {data.shape}, expected (?, {expected_timesteps}, {expected_features})")
                return False, 0.5
            
            # Get reconstruction error
            reconstruction = self.lstm_model.predict(data, verbose=0)
            mse = np.mean(np.power(data - reconstruction, 2), axis=(1, 2))
            
            # Calculate anomaly score
            anomaly_score = float(mse[0] / (self.threshold + 1e-8))
            anomaly_score = min(anomaly_score, 1.0)
            
            is_anomaly = mse[0] > self.threshold
            return is_anomaly, anomaly_score
            
        except Exception as e:
            print(f"❌ Detection error: {e}")
            return False, 0.5

# Global instance
model_loader = ModelLoader()

if __name__ == "__main__":
    print("🧪 Testing model loader...")
    success = model_loader.load_models()
    
    if success and model_loader.is_loaded:
        # Get expected input shape
        timesteps = model_loader.lstm_model.input_shape[1]
        features = model_loader.lstm_model.input_shape[2]
        print(f"📊 Model expects: {timesteps} timesteps, {features} features")
        
        # Test with proper data
        test_data = np.random.normal(0, 1, (1, timesteps, features))
        is_anomaly, score = model_loader.is_anomalous(test_data)
        print(f"📊 Test result: Anomaly={is_anomaly}, Score={score:.3f}")
        
        # Test with 2D data (single sequence)
        test_data_2d = np.random.normal(0, 1, (timesteps, features))
        is_anomaly_2d, score_2d = model_loader.is_anomalous(test_data_2d)
        print(f"📊 2D test result: Anomaly={is_anomaly_2d}, Score={score_2d:.3f}")
    
    print("✅ Model loader completed!")