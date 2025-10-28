# src/zero_trust_auth.py
import asyncio
import time
import hashlib
import jwt
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import numpy as np
from enum import Enum

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium" 
    HIGH = "high"
    CRITICAL = "critical"

class DeviceHealth(Enum):
    HEALTHY = "healthy"
    SUSPICIOUS = "suspicious"
    COMPROMISED = "compromised"

class ZeroTrustAuthentication:
    def __init__(self):
        self.active_sessions = {}
        self.user_profiles = {}
        self.device_registry = {}
        self.access_logs = []
        self.mfa_attempts = {}
        self.risk_threshold = 0.7
        
        # Initialize default policies
        self.security_policies = {
            'session_timeout': 3600,  # 1 hour
            'max_login_attempts': 3,
            'mfa_required': True,
            'device_verification': True,
            'continuous_monitoring': True
        }
        
    async def initialize(self):
        """Initialize Zero-Trust Authentication System"""
        print("🛡️ Initializing Zero-Trust Authentication System...")
        
        # Load user profiles and device registry
        await self._load_default_profiles()
        
        print("✅ Zero-Trust Authentication initialized successfully")
        return True
    
    async def _load_default_profiles(self):
        """Load default user and device profiles"""
        # Default user roles and permissions
        self.user_profiles = {
            'doctor_001': {
                'role': 'doctor',
                'permissions': ['read_patient_records', 'write_medical_notes'],
                'usual_location': 'hospital_main',
                'usual_hours': {'start': '08:00', 'end': '18:00'},
                'trust_score': 0.9
            },
            'nurse_001': {
                'role': 'nurse', 
                'permissions': ['read_patient_records', 'update_vitals'],
                'usual_location': 'hospital_wing_a',
                'usual_hours': {'start': '07:00', 'end': '19:00'},
                'trust_score': 0.8
            },
            'admin_001': {
                'role': 'administrator',
                'permissions': ['system_admin', 'user_management', 'access_logs'],
                'usual_location': 'admin_office', 
                'usual_hours': {'start': '09:00', 'end': '17:00'},
                'trust_score': 0.95
            },
            'patient_001': {
                'role': 'patient',
                'permissions': ['read_own_records'],
                'usual_location': 'home',
                'usual_hours': {'start': '00:00', 'end': '23:59'},
                'trust_score': 0.7
            }
        }
        
        # Default device profiles
        self.device_registry = {
            'device_med_001': {'user_id': 'doctor_001', 'device_type': 'hospital_tablet', 'os': 'iOS', 'last_seen': datetime.now()},
            'device_nurse_001': {'user_id': 'nurse_001', 'device_type': 'mobile', 'os': 'Android', 'last_seen': datetime.now()},
            'device_admin_001': {'user_id': 'admin_001', 'device_type': 'workstation', 'os': 'Windows', 'last_seen': datetime.now()},
        }
    
    async def authenticate_user(self, username: str, password: str, device_id: str, 
                              location: str = None, context: Dict = None) -> Dict:
        """
        Zero-Trust User Authentication Flow
        """
        print(f"🔐 Zero-Trust Authentication for user: {username}")
        
        auth_result = {
            'success': False,
            'access_granted': False,
            'risk_level': RiskLevel.HIGH,
            'required_actions': [],
            'session_token': None,
            'message': ''
        }
        
        try:
            # Step 1: Basic Credential Validation
            if not await self._validate_credentials(username, password):
                auth_result['message'] = 'Invalid credentials'
                await self._log_access_attempt(username, device_id, False, 'invalid_credentials')
                return auth_result
            
            # Step 2: Device Health Check
            device_health = await self._check_device_health(device_id, username)
            if device_health == DeviceHealth.COMPROMISED:
                auth_result['message'] = 'Device compromised'
                await self._log_access_attempt(username, device_id, False, 'compromised_device')
                return auth_result
            
            # Step 3: Risk Assessment
            risk_assessment = await self._assess_risk(username, device_id, location, context)
            auth_result['risk_level'] = risk_assessment['risk_level']
            auth_result['risk_score'] = risk_assessment['risk_score']
            
            # Step 4: MFA Verification (if required)
            if self.security_policies['mfa_required'] or risk_assessment['risk_score'] > 0.3:
                mfa_result = await self._verify_mfa(username, device_id)
                if not mfa_result['success']:
                    auth_result['required_actions'] = ['mfa_verification']
                    auth_result['message'] = 'MFA verification required'
                    return auth_result
            
            # Step 5: Access Decision
            if risk_assessment['risk_score'] < self.risk_threshold:
                # Grant access with appropriate session
                session_token = await self._create_session(username, device_id, risk_assessment)
                auth_result.update({
                    'success': True,
                    'access_granted': True,
                    'session_token': session_token,
                    'message': 'Access granted with continuous monitoring'
                })
            else:
                # High risk - require additional verification
                auth_result['required_actions'] = ['additional_verification', 'admin_approval']
                auth_result['message'] = 'High risk detected - additional verification required'
            
            await self._log_access_attempt(username, device_id, auth_result['access_granted'], 
                                         'success' if auth_result['access_granted'] else 'high_risk')
            
        except Exception as e:
            auth_result['message'] = f'Authentication error: {str(e)}'
            await self._log_access_attempt(username, device_id, False, 'system_error')
        
        return auth_result
    
    async def _validate_credentials(self, username: str, password: str) -> bool:
        """Validate user credentials"""
        # In production, this would verify against secure user store
        expected_password_hash = hashlib.sha256(f"password123_{username}".encode()).hexdigest()
        input_password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        return expected_password_hash == input_password_hash and username in self.user_profiles
    
    async def _check_device_health(self, device_id: str, username: str) -> DeviceHealth:
        """Check device health and compliance"""
        if device_id not in self.device_registry:
            return DeviceHealth.SUSPICIOUS
        
        device = self.device_registry[device_id]
        
        # Check if device is registered to user
        if device['user_id'] != username:
            return DeviceHealth.COMPROMISED
        
        # Check device last seen (should be recent)
        time_since_last_seen = datetime.now() - device['last_seen']
        if time_since_last_seen > timedelta(days=30):
            return DeviceHealth.SUSPICIOUS
        
        # Simulate device security checks
        security_checks = [
            self._check_os_security(device['os']),
            self._check_device_encryption(device_id),
            self._check_antivirus_status(device_id)
        ]
        
        healthy_checks = sum(security_checks)
        
        if healthy_checks >= 2:
            return DeviceHealth.HEALTHY
        elif healthy_checks >= 1:
            return DeviceHealth.SUSPICIOUS
        else:
            return DeviceHealth.COMPROMISED
    
    async def _assess_risk(self, username: str, device_id: str, location: str, context: Dict) -> Dict:
        """Comprehensive risk assessment"""
        risk_score = 0.0
        risk_factors = []
        
        user_profile = self.user_profiles.get(username, {})
        
        # Factor 1: Location Anomaly
        location_risk = await self._assess_location_risk(username, location)
        risk_score += location_risk['score']
        risk_factors.extend(location_risk['factors'])
        
        # Factor 2: Time Anomaly  
        time_risk = await self._assess_time_risk(username)
        risk_score += time_risk['score']
        risk_factors.extend(time_risk['factors'])
        
        # Factor 3: Device Anomaly
        device_risk = await self._assess_device_risk(username, device_id)
        risk_score += device_risk['score'] 
        risk_factors.extend(device_risk['factors'])
        
        # Factor 4: Behavioral Anomaly
        behavioral_risk = await self._assess_behavioral_risk(username, context)
        risk_score += behavioral_risk['score']
        risk_factors.extend(behavioral_risk['factors'])
        
        # Normalize risk score
        risk_score = min(1.0, risk_score)
        
        # Determine risk level
        if risk_score >= 0.8:
            risk_level = RiskLevel.CRITICAL
        elif risk_score >= 0.6:
            risk_level = RiskLevel.HIGH
        elif risk_score >= 0.4:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'risk_factors': risk_factors
        }
    
    async def _assess_location_risk(self, username: str, current_location: str) -> Dict:
        """Assess risk based on location"""
        user_profile = self.user_profiles.get(username, {})
        usual_location = user_profile.get('usual_location', 'unknown')
        
        risk_score = 0.0
        factors = []
        
        if current_location != usual_location:
            risk_score += 0.3
            factors.append(f"Location anomaly: {current_location} vs usual {usual_location}")
        
        # Simulate geographic distance calculation
        if current_location and usual_location:
            location_distance = self._calculate_location_distance(current_location, usual_location)
            if location_distance > 100:  # More than 100km from usual location
                risk_score += 0.4
                factors.append(f"Geographic anomaly: {location_distance}km from usual location")
        
        return {'score': risk_score, 'factors': factors}
    
    async def _assess_time_risk(self, username: str) -> Dict:
        """Assess risk based on time patterns"""
        user_profile = self.user_profiles.get(username, {})
        usual_hours = user_profile.get('usual_hours', {})
        
        risk_score = 0.0
        factors = []
        current_time = datetime.now().time()
        
        if usual_hours:
            start_time = datetime.strptime(usual_hours['start'], '%H:%M').time()
            end_time = datetime.strptime(usual_hours['end'], '%H:%M').time()
            
            if not (start_time <= current_time <= end_time):
                risk_score += 0.2
                factors.append("Access outside usual hours")
        
        # Check for unusual access patterns
        recent_accesses = [log for log in self.access_logs 
                          if log['username'] == username and 
                          log['timestamp'] > datetime.now() - timedelta(hours=1)]
        
        if len(recent_accesses) > 5:  # More than 5 accesses in last hour
            risk_score += 0.3
            factors.append("Unusual access frequency")
        
        return {'score': risk_score, 'factors': factors}
    
    async def _assess_device_risk(self, username: str, device_id: str) -> Dict:
        """Assess risk based on device factors"""
        risk_score = 0.0
        factors = []
        
        if device_id not in self.device_registry:
            risk_score += 0.5
            factors.append("Unregistered device")
        else:
            device = self.device_registry[device_id]
            if device['user_id'] != username:
                risk_score += 0.6
                factors.append("Device registered to different user")
            
            # Check device type anomalies
            if device['device_type'] == 'mobile' and username.startswith('admin'):
                risk_score += 0.2
                factors.append("Admin accessing from mobile device")
        
        return {'score': risk_score, 'factors': factors}
    
    async def _assess_behavioral_risk(self, username: str, context: Dict) -> Dict:
        """Assess risk based on behavioral patterns"""
        risk_score = 0.0
        factors = []
        
        # Simulate behavioral analysis
        if context and context.get('unusual_behavior', False):
            risk_score += 0.3
            factors.append("Unusual behavior pattern detected")
        
        # Check user trust score
        user_profile = self.user_profiles.get(username, {})
        trust_score = user_profile.get('trust_score', 0.5)
        if trust_score < 0.6:
            risk_score += 0.4
            factors.append(f"Low user trust score: {trust_score}")
        
        return {'score': risk_score, 'factors': factors}
    
    async def _verify_mfa(self, username: str, device_id: str) -> Dict:
        """Multi-Factor Authentication verification"""
        print(f"📱 Sending MFA verification to {username}...")
        
        # Simulate MFA code generation and verification
        mfa_code = str(secrets.randbelow(1000000)).zfill(6)
        
        # In production, this would send via SMS/email/app
        print(f"🔢 MFA Code for {username}: {mfa_code} (Simulated)")
        
        # Simulate user input (in real system, this would come from UI)
        # For demo, we'll auto-verify after short delay
        await asyncio.sleep(1)
        
        # Simulate successful verification
        return {
            'success': True,
            'method': 'totp',
            'timestamp': datetime.now()
        }
    
    async def _create_session(self, username: str, device_id: str, risk_assessment: Dict) -> str:
        """Create secure session with appropriate restrictions"""
        session_id = secrets.token_urlsafe(32)
        
        # Session restrictions based on risk level
        session_duration = 3600  # Default 1 hour
        if risk_assessment['risk_level'] in [RiskLevel.MEDIUM, RiskLevel.HIGH]:
            session_duration = 900  # 15 minutes for higher risk
        
        session_data = {
            'username': username,
            'device_id': device_id,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(seconds=session_duration),
            'risk_level': risk_assessment['risk_level'],
            'permissions': self.user_profiles[username]['permissions'],
            'last_activity': datetime.now()
        }
        
        self.active_sessions[session_id] = session_data
        
        # Update device registry
        if device_id in self.device_registry:
            self.device_registry[device_id]['last_seen'] = datetime.now()
        
        return session_id
    
    async def validate_session(self, session_token: str, action: str = None) -> Dict:
        """Validate session and check permissions"""
        if session_token not in self.active_sessions:
            return {'valid': False, 'message': 'Invalid session'}
        
        session = self.active_sessions[session_token]
        
        # Check session expiration
        if datetime.now() > session['expires_at']:
            del self.active_sessions[session_token]
            return {'valid': False, 'message': 'Session expired'}
        
        # Check permissions for specific action
        if action and action not in session['permissions']:
            return {'valid': False, 'message': 'Insufficient permissions'}
        
        # Update last activity
        session['last_activity'] = datetime.now()
        
        return {
            'valid': True,
            'username': session['username'],
            'permissions': session['permissions'],
            'risk_level': session['risk_level']
        }
    
    async def continuous_monitoring(self, session_token: str, user_actions: List[str]) -> Dict:
        """Continuous monitoring of active session"""
        session_validation = await self.validate_session(session_token)
        if not session_validation['valid']:
            return {'action_required': 'reauth', 'message': 'Session invalid'}
        
        username = session_validation['username']
        
        # Analyze user behavior during session
        behavioral_risk = await self._analyze_session_behavior(username, user_actions)
        
        if behavioral_risk > 0.8:
            # High risk behavior detected - terminate session
            del self.active_sessions[session_token]
            return {
                'action_required': 'terminate',
                'message': 'Suspicious behavior detected - session terminated'
            }
        elif behavioral_risk > 0.6:
            # Medium risk - require reauthentication
            return {
                'action_required': 'reauth', 
                'message': 'Unusual behavior detected - reauthentication required'
            }
        
        return {'action_required': 'none', 'message': 'Session healthy'}
    
    async def _analyze_session_behavior(self, username: str, user_actions: List[str]) -> float:
        """Analyze user behavior during session for anomalies"""
        risk_score = 0.0
        
        # Check for unusual action patterns
        unusual_actions = [action for action in user_actions if 'delete' in action or 'admin' in action]
        if unusual_actions and not username.startswith('admin'):
            risk_score += 0.5
        
        # Check action frequency
        if len(user_actions) > 50:  # Too many actions in short time
            risk_score += 0.3
        
        # Check for access to unusual resources
        if any('sensitive' in action for action in user_actions):
            risk_score += 0.4
        
        return min(1.0, risk_score)
    
    async def _log_access_attempt(self, username: str, device_id: str, success: bool, reason: str):
        """Log access attempts for audit and analysis"""
        log_entry = {
            'timestamp': datetime.now(),
            'username': username,
            'device_id': device_id,
            'success': success,
            'reason': reason,
            'ip_address': '127.0.0.1'  # In production, get real IP
        }
        
        self.access_logs.append(log_entry)
        
        # Keep only last 1000 logs
        if len(self.access_logs) > 1000:
            self.access_logs = self.access_logs[-1000:]
    
    def _calculate_location_distance(self, loc1: str, loc2: str) -> float:
        """Simulate location distance calculation"""
        # In production, use geolocation APIs
        return abs(hash(loc1) % 1000 - hash(loc2) % 1000)
    
    def _check_os_security(self, os: str) -> bool:
        """Check OS security status"""
        return os in ['Windows', 'iOS', 'Android']  # Simulate security check
    
    def _check_device_encryption(self, device_id: str) -> bool:
        """Check if device encryption is enabled"""
        return secrets.randbelow(2) == 1  # Simulate random result
    
    def _check_antivirus_status(self, device_id: str) -> bool:
        """Check antivirus status"""
        return secrets.randbelow(2) == 1  # Simulate random result
    
    async def get_status(self) -> Dict:
        """Get system status"""
        return {
            'healthy': True,
            'active_sessions': len(self.active_sessions),
            'registered_users': len(self.user_profiles),
            'registered_devices': len(self.device_registry),
            'access_logs': len(self.access_logs)
        }
    
    async def shutdown(self):
        """Shutdown Zero-Trust system"""
        print("🔒 Shutting down Zero-Trust Authentication...")
        self.active_sessions.clear()

# Global instance
zero_trust_auth = ZeroTrustAuthentication()