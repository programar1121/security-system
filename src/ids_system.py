import asyncio
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import tensorflow as tf
from tensorflow.keras.models import load_model, Model
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense
from tensorflow.keras.optimizers import Adam
import joblib
from src.config import config

@dataclass
class NetworkPacket:
    src_ip: str
    dst_ip: str
    protocol: str
    payload_size: int
    timestamp: datetime
    flags: str
    tcp_flags: int = 0
    packet_length: int = 0
    time_delta: float = 0.0

@dataclass
class SecurityAlert:
    alert_id: str
    threat_level: str
    description: str
    source_ip: str
    destination_ip: str
    protocol: str
    timestamp: datetime
    confidence: float
    detection_method: str
    packet_details: Dict

class LSTMAnomalyDetector:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.sequence_buffer = []
        self.sequence_length = config.SEQUENCE_LENGTH
        self.threshold = config.ANOMALY_THRESHOLD
        
    async def initialize(self):
        """Load the trained LSTM model and scaler with fallback"""
        try:
            # Try to load existing model
            self.model = load_model(config.MODEL_PATH)
            self.scaler = joblib.load(config.SCALER_PATH)
            print(f"✅ LSTM model loaded: {self.model.input_shape}")
            return True
        except Exception as e:
            print(f"❌ Failed to load LSTM model: {e}")
            print("🔄 Attempting to create a simple model for demonstration...")
            return await self._create_simple_model()
            
    async def _create_simple_model(self):
        """Create a simple model for demonstration if loading fails"""
        try:
            # Create a simple model architecture
            def build_simple_autoencoder(seq_len, num_features):
                inputs = Input(shape=(seq_len, num_features))
                encoded = LSTM(32, activation='relu', return_sequences=False)(inputs)
                decoded = RepeatVector(seq_len)(encoded)
                decoded = LSTM(32, activation='relu', return_sequences=True)(decoded)
                outputs = TimeDistributed(Dense(num_features))(decoded)
                model = Model(inputs, outputs)
                model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
                return model
            
            # Create dummy scaler with 7 features (matching our feature extractor)
            from sklearn.preprocessing import StandardScaler
            self.scaler = StandardScaler()
            dummy_data = np.random.rand(100, 7)
            self.scaler.fit(dummy_data)
            
            # Create and train a simple model quickly
            self.model = build_simple_autoencoder(10, 7)
            
            # Generate some dummy training data
            X_dummy = np.random.rand(100, 10, 7)
            self.model.fit(X_dummy, X_dummy, epochs=1, batch_size=32, verbose=0)
            
            print("✅ Created simple demonstration model")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create simple model: {e}")
            return False
            
    def _extract_features(self, packet: NetworkPacket) -> List[float]:
        """Extract features for LSTM model"""
        features = [
            packet.payload_size,
            packet.packet_length,
            float(hash(packet.protocol) % 1000),
            packet.tcp_flags,
            packet.time_delta,
            len(packet.src_ip),
            len(packet.dst_ip),
        ]
        
        # Ensure feature dimension matches training
        if self.scaler and hasattr(self.scaler, 'n_features_in_'):
            expected_features = self.scaler.n_features_in_
            if len(features) < expected_features:
                features.extend([0.0] * (expected_features - len(features)))
            elif len(features) > expected_features:
                features = features[:expected_features]
            
        return features
        
    async def analyze_packet(self, packet: NetworkPacket) -> Tuple[bool, float, Dict]:
        """Analyze packet using LSTM autoencoder"""
        try:
            if self.model is None:
                return False, 0.0, {'error': 'Model not initialized'}
                
            features = self._extract_features(packet)
            self.sequence_buffer.append(features)
            
            # Maintain sequence length
            if len(self.sequence_buffer) > self.sequence_length:
                self.sequence_buffer.pop(0)
                
            # Check if we have a complete sequence
            if len(self.sequence_buffer) == self.sequence_length:
                sequence = np.array([self.sequence_buffer])
                
                # Scale sequence if scaler is available
                if self.scaler:
                    sequence_flat = sequence.reshape(-1, len(features))
                    sequence_scaled = self.scaler.transform(sequence_flat)
                    sequence_scaled = sequence_scaled.reshape(1, self.sequence_length, -1)
                else:
                    sequence_scaled = sequence
                
                # Get reconstruction
                reconstructed = self.model.predict(sequence_scaled, verbose=0)
                
                # Calculate error
                mse = np.mean(np.square(sequence_scaled - reconstructed))
                is_anomaly = mse > self.threshold
                
                return is_anomaly, mse, {
                    'reconstruction_error': mse,
                    'sequence_ready': True,
                    'features_used': len(features)
                }
            else:
                return False, 0.0, {
                    'reconstruction_error': 0.0,
                    'sequence_ready': False,
                    'features_used': len(features)
                }
                
        except Exception as e:
            print(f"LSTM analysis error: {e}")
            return False, 0.0, {'error': str(e)}
        
    
class RuleBasedDetection:
    """Complementary rule-based detection engine"""
    
    def __init__(self):
        self.suspicious_ports = [22, 23, 1433, 3389]
        self.rate_limits = {}
        
    async def analyze_packet(self, packet: NetworkPacket) -> Tuple[bool, Dict]:
        """Apply rule-based detection rules"""
        rules_triggered = []
        confidence = 0.0
        
        # Simple rule examples
        if packet.payload_size > 2000:  # Large payload
            rules_triggered.append("large_payload")
            confidence = max(confidence, 0.7)
            
        if packet.protocol == "TCP" and packet.tcp_flags == 0:
            rules_triggered.append("suspicious_flags")
            confidence = max(confidence, 0.6)
            
        # Rate limiting detection
        if await self._detect_rate_limiting(packet):
            rules_triggered.append("rate_limit")
            confidence = max(confidence, 0.8)
            
        is_anomaly = len(rules_triggered) > 0
        
        return is_anomaly, {
            'rules_triggered': rules_triggered,
            'confidence': confidence,
            'rule_name': " + ".join(rules_triggered) if rules_triggered else "None"
        }
        
    async def _detect_rate_limiting(self, packet: NetworkPacket) -> bool:
        """Detect excessive request rates"""
        current_minute = datetime.now().strftime("%Y-%m-%d %H:%M")
        key = f"{packet.src_ip}_{current_minute}"
        
        self.rate_limits[key] = self.rate_limits.get(key, 0) + 1
        
        # Trigger if more than 100 packets per minute from same IP
        return self.rate_limits[key] > 100

class AlertSystem:
    """Simple alert system"""
    
    async def send_alert(self, alert: SecurityAlert):
        """Send alert to console"""
        print(f"🚨 SECURITY ALERT [{alert.threat_level}]")
        print(f"   Source: {alert.source_ip} -> {alert.destination_ip}")
        print(f"   Method: {alert.detection_method}")
        print(f"   Confidence: {alert.confidence:.4f}")
        print(f"   Description: {alert.description}")
        print("-" * 50)

class EnhancedIntrusionDetectionSystem:
    def __init__(self):
        self.lstm_detector = LSTMAnomalyDetector()
        self.rule_engine = RuleBasedDetection()
        self.alert_system = AlertSystem()
        self.is_monitoring = False
        self.detection_history = []
        self.stats = {
            'total_packets': 0,
            'anomalies_detected': 0,
            'false_positives': 0,
            'start_time': None
        }
        
    async def initialize(self, model_loader=None):
        """Initialize IDS with optional model loader"""
        print("🔍 Initializing Enhanced Intrusion Detection System...")
        
        if model_loader:
            self.model_loader = model_loader
            print("✅ IDS using provided model loader")
        else:
            # Fallback to creating own loader
            from compatible_model_loader import compatible_loader
            self.model_loader = compatible_loader
            if not self.model_loader.load_models():
                print("❌ IDS model loading failed")
                return False
        
        print("✅ Enhanced IDS initialized successfully")
        return True
        
    async def start_monitoring(self):
        """Start the monitoring process"""
        if not self.is_monitoring:
            self.is_monitoring = True
            print("🔍 Starting network monitoring...")
            
            # Start packet processing loop
            asyncio.create_task(self._packet_processing_loop())
            
    async def _packet_processing_loop(self):
        """Main packet processing loop"""
        async for packet in self._simulate_packet_stream():
            if not self.is_monitoring:
                break
                
            self.stats['total_packets'] += 1
            
            # LSTM Analysis
            lstm_anomaly, lstm_confidence, lstm_details = await self.lstm_detector.analyze_packet(packet)
            
            # Rule-based Analysis
            rule_anomaly, rule_details = await self.rule_engine.analyze_packet(packet)
            
            # Combined decision
            if lstm_anomaly or rule_anomaly:
                await self._handle_threat_detection(packet, lstm_anomaly, rule_anomaly, lstm_confidence, rule_details)
                
            # Log every 100 packets
            if self.stats['total_packets'] % 100 == 0:
                print(f"📦 Processed {self.stats['total_packets']} packets")
                
    async def _handle_threat_detection(self, packet: NetworkPacket, lstm_anomaly: bool, 
                                     rule_anomaly: bool, lstm_confidence: float, 
                                     rule_details: Dict):
        """Handle detected threats"""
        # Determine threat level
        if lstm_anomaly and rule_anomaly:
            threat_level = "CRITICAL"
            confidence = max(lstm_confidence, rule_details.get('confidence', 0))
            description = "Multiple detection methods identified threat"
        elif lstm_anomaly:
            threat_level = "HIGH"
            confidence = lstm_confidence
            description = f"LSTM anomaly detected (confidence: {lstm_confidence:.4f})"
        else:
            threat_level = "MEDIUM"
            confidence = rule_details.get('confidence', 0)
            description = f"Rule-based threat: {rule_details.get('rule_name', 'Unknown')}"
            
        # Create alert
        alert = SecurityAlert(
            alert_id=f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            threat_level=threat_level,
            description=description,
            source_ip=packet.src_ip,
            destination_ip=packet.dst_ip,
            protocol=packet.protocol,
            timestamp=datetime.now(),
            confidence=confidence,
            detection_method="LSTM+Rules" if lstm_anomaly and rule_anomaly else 
                           "LSTM" if lstm_anomaly else "Rules",
            packet_details={
                'payload_size': packet.payload_size,
                'flags': packet.flags,
                'reconstruction_error': lstm_confidence,
                'rules_triggered': rule_details.get('rules_triggered', [])
            }
        )
        
        # Store alert
        self.detection_history.append(alert)
        self.stats['anomalies_detected'] += 1
        
        # Send alert
        await self.alert_system.send_alert(alert)
        
    async def _simulate_packet_stream(self):
        """Simulate network traffic for testing"""
        protocols = ['TCP', 'UDP', 'HTTP', 'MQTT', 'HTTPS']
        
        while self.is_monitoring:
            # Simulate normal traffic with occasional anomalies
            is_anomaly = np.random.random() < 0.05  # 5% anomaly rate
            
            if is_anomaly:
                # Generate anomalous packet
                packet = NetworkPacket(
                    src_ip=f"10.0.0.{np.random.randint(1, 50)}",
                    dst_ip="192.168.1.100",
                    protocol=np.random.choice(protocols),
                    payload_size=np.random.randint(1500, 5000),  # Large payload
                    timestamp=datetime.now(),
                    flags="",
                    tcp_flags=0,  # Suspicious flags
                    packet_length=np.random.randint(1500, 5000),
                    time_delta=np.random.uniform(0.1, 5.0)  # Large time delta
                )
            else:
                # Generate normal packet
                packet = NetworkPacket(
                    src_ip=f"192.168.1.{np.random.randint(1, 255)}",
                    dst_ip=f"10.0.0.{np.random.randint(1, 255)}",
                    protocol=np.random.choice(protocols),
                    payload_size=np.random.randint(64, 1500),
                    timestamp=datetime.now(),
                    flags="",
                    tcp_flags=np.random.randint(1, 255),
                    packet_length=np.random.randint(64, 1500),
                    time_delta=np.random.uniform(0.001, 0.1)
                )
                
            yield packet
            await asyncio.sleep(0.01)  # Control packet rate
            
    async def get_status(self) -> Dict:
        """Get current system status"""
        return {
            'healthy': self.is_monitoring,
            'total_packets': self.stats['total_packets'],
            'anomalies_detected': self.stats['anomalies_detected'],
            'false_positives': self.stats['false_positives'],
            'uptime': str(datetime.now() - self.stats['start_time']) if self.stats['start_time'] else "0:00:00",
            'sequence_ready': len(self.lstm_detector.sequence_buffer) == self.lstm_detector.sequence_length
        }
        
    async def update_threshold(self, new_threshold: float):
        """Update LSTM detection threshold"""
        self.lstm_detector.threshold = new_threshold
        print(f"🔧 LSTM threshold updated to: {new_threshold}")
        
    async def shutdown(self):
        """Shutdown the IDS"""
        self.is_monitoring = False
        print("✅ IDS shut down")