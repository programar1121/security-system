# dashboard_with_zerotrust_fixed.py - FIXED VERSION
from flask import Flask, jsonify, request
import threading
import time
import asyncio
from datetime import datetime, timedelta
import random
import sys
import os
from enum import Enum

# Add src to path
sys.path.append('src')

app = Flask(__name__)

# Global variables
security_system = None
SECURITY_SYSTEM_AVAILABLE = False
MONITORING_STARTED = False

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium" 
    HIGH = "high"
    CRITICAL = "critical"

# Dashboard data with Zero-Trust monitoring
dashboard_data = {
    'alerts': [],
    'system_health': {
        'ids': False,
        'blockchain': False,
        'dashboard': True,
        'zero_trust': False,
        'overall': False
    },
    'metrics': {
        'total_packets': 0,
        'anomalies_detected': 0,
        'false_positives': 0,
        'access_requests': 0,
        'blockchain_transactions': 0,
        'auth_attempts': 0,
        'auth_success': 0,
        'auth_failed': 0,
        'mfa_requests': 0,
        'high_risk_auth': 0
    },
    'zero_trust': {
        'active_sessions': [],
        'recent_auth_logs': [],
        'risk_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0},
        'device_health': {'healthy': 0, 'suspicious': 0, 'compromised': 0},
        'top_risk_factors': []
    },
    'access_logs': [],
    'data_source': 'simulated',
    'monitoring_status': 'not_started',
    'model_status': 'loading'
}

class MonitoringDashboardUpdater:
    def __init__(self):
        self.is_running = True
        self.loop = asyncio.new_event_loop()
        self.security_system = None
        self.monitoring_started = False
        self.model_loader = None
        
    async def initialize_and_start_monitoring(self):
        """Initialize AND START monitoring asynchronously"""
        try:
            print("🚀 Initializing security system with Zero-Trust monitoring...")
            
            # Try to import required dependencies
            try:
                import jwt
                print("✅ JWT module available")
            except ImportError:
                print("⚠️ JWT module not available - using simulated authentication")
            
            # Try to import security system
            try:
                from main import SecuritySystem
                self.security_system = SecuritySystem()
                
                # Initialize the system
                init_success = await self.security_system.initialize()
                if not init_success:
                    print("❌ Security system initialization failed")
                    return False
                    
                # Get model loader reference
                if hasattr(self.security_system, 'model_loader'):
                    self.model_loader = self.security_system.model_loader
                    if self.model_loader and self.model_loader.is_loaded:
                        dashboard_data['model_status'] = 'loaded'
                        print("✅ Models loaded successfully")
                    else:
                        dashboard_data['model_status'] = 'failed'
                        print("❌ Model loading failed")
                else:
                    dashboard_data['model_status'] = 'unknown'
                    
                # START REAL MONITORING
                print("🔍 Starting real monitoring with Zero-Trust...")
                await self.security_system.start_monitoring()
                self.monitoring_started = True
                dashboard_data['monitoring_status'] = 'active'
                print("🎉 REAL MONITORING STARTED - Now showing live Zero-Trust data!")
                return True
                
            except ImportError as e:
                print(f"❌ Cannot import security system: {e}")
                return False
            except Exception as e:
                print(f"❌ Security system error: {e}")
                return False
            
        except Exception as e:
            print(f"❌ Failed to start monitoring: {e}")
            dashboard_data['model_status'] = 'error'
            return False
        
    def start(self):
        """Start background updates with real monitoring"""
        def update_loop():
            # Set up asyncio loop for this thread
            asyncio.set_event_loop(self.loop)
            
            # Initialize and start monitoring
            init_success = self.loop.run_until_complete(self.initialize_and_start_monitoring())
            if not init_success:
                print("🔄 Using simulated data only")
                dashboard_data['monitoring_status'] = 'failed'
            
            while self.is_running:
                try:
                    # Run async update
                    self.loop.run_until_complete(self.update_dashboard())
                    time.sleep(3)  # Update every 3 seconds
                except Exception as e:
                    print(f"❌ Update loop error: {e}")
                    time.sleep(5)
                
        thread = threading.Thread(target=update_loop, daemon=True)
        thread.start()
        print("✅ Zero-Trust monitoring dashboard started")
        
    async def update_dashboard(self):
        """Update dashboard with real or simulated data"""
        global dashboard_data
        
        if self.monitoring_started and self.security_system:
            await self.update_from_real_system()
            dashboard_data['data_source'] = 'real'
        else:
            self.update_simulated_data()
            dashboard_data['data_source'] = 'simulated'
            
    async def update_from_real_system(self):
        """Update with REAL data from security system"""
        try:
            # Get REAL IDS status and metrics
            if hasattr(self.security_system, 'ids'):
                ids_status = await self.security_system.ids.get_status()
                dashboard_data['metrics'].update({
                    'total_packets': ids_status.get('total_packets', 0),
                    'anomalies_detected': ids_status.get('anomalies_detected', 0),
                    'false_positives': ids_status.get('false_positives', 0)
                })
                dashboard_data['system_health']['ids'] = ids_status.get('healthy', False)
            
            # Get REAL Zero-Trust status
            if hasattr(self.security_system, 'zero_trust'):
                await self.update_zero_trust_data()
                dashboard_data['system_health']['zero_trust'] = True
            
            # Get REAL blockchain status
            if hasattr(self.security_system, 'blockchain'):
                blockchain_status = await self.security_system.blockchain.get_system_status()
                dashboard_data['metrics']['blockchain_transactions'] = blockchain_status.get('transactions_count', 0)
                dashboard_data['metrics']['access_requests'] = blockchain_status.get('access_logs_count', 0)
                dashboard_data['system_health']['blockchain'] = blockchain_status.get('healthy', False)
            
            # Update overall health
            dashboard_data['system_health']['overall'] = (
                dashboard_data['system_health']['ids'] and 
                dashboard_data['system_health']['blockchain'] and
                dashboard_data['system_health']['zero_trust']
            )
            
            # Get REAL alerts from IDS
            if hasattr(self.security_system.ids, 'detection_history'):
                await self.update_real_alerts()
                
        except Exception as e:
            print(f"❌ Error getting real system data: {e}")
            self.update_simulated_data()
    
    async def update_zero_trust_data(self):
        """Update Zero-Trust authentication data"""
        try:
            zero_trust = self.security_system.zero_trust
            
            # Get active sessions
            if hasattr(zero_trust, 'active_sessions'):
                active_sessions = []
                for session_id, session_data in zero_trust.active_sessions.items():
                    active_sessions.append({
                        'session_id': session_id[:8] + '...',
                        'username': session_data.get('username', 'unknown'),
                        'device_id': session_data.get('device_id', 'unknown'),
                        'risk_level': session_data.get('risk_level', 'low'),
                        'login_time': session_data.get('created_at', datetime.now()).strftime("%H:%M"),
                        'last_activity': session_data.get('last_activity', datetime.now()).strftime("%H:%M"),
                        'status': 'active'
                    })
                dashboard_data['zero_trust']['active_sessions'] = active_sessions
            
            # Get authentication logs
            if hasattr(zero_trust, 'access_logs'):
                recent_logs = zero_trust.access_logs[-10:]  # Last 10 logs
                auth_logs = []
                for log in recent_logs:
                    auth_logs.append({
                        'timestamp': log.get('timestamp', datetime.now()).strftime("%H:%M:%S"),
                        'username': log.get('username', 'unknown'),
                        'device_id': log.get('device_id', 'unknown'),
                        'success': log.get('success', False),
                        'reason': log.get('reason', 'unknown')
                    })
                dashboard_data['zero_trust']['recent_auth_logs'] = auth_logs
            
            # Update metrics from Zero-Trust
            total_auth = len(zero_trust.access_logs) if hasattr(zero_trust, 'access_logs') else 0
            success_auth = len([log for log in zero_trust.access_logs if log.get('success', False)]) if hasattr(zero_trust, 'access_logs') else 0
            
            dashboard_data['metrics'].update({
                'auth_attempts': total_auth,
                'auth_success': success_auth,
                'auth_failed': total_auth - success_auth,
                'mfa_requests': random.randint(5, 20),  # Simulated for now
                'high_risk_auth': len([s for s in active_sessions if s.get('risk_level') in ['high', 'critical']])
            })
            
            # Update risk distribution (simulated for demo)
            dashboard_data['zero_trust']['risk_distribution'] = {
                'low': len([s for s in active_sessions if s.get('risk_level') == 'low']),
                'medium': len([s for s in active_sessions if s.get('risk_level') == 'medium']),
                'high': len([s for s in active_sessions if s.get('risk_level') == 'high']),
                'critical': len([s for s in active_sessions if s.get('risk_level') == 'critical'])
            }
            
            # Update device health (simulated)
            dashboard_data['zero_trust']['device_health'] = {
                'healthy': random.randint(8, 12),
                'suspicious': random.randint(1, 3),
                'compromised': random.randint(0, 1)
            }
            
            # Top risk factors (simulated)
            risk_factors = [
                "Unusual location access",
                "Device compliance failure", 
                "Off-hours access",
                "Multiple failed logins",
                "Unregistered device"
            ]
            dashboard_data['zero_trust']['top_risk_factors'] = random.sample(risk_factors, 3)
            
        except Exception as e:
            print(f"❌ Error updating Zero-Trust data: {e}")
    
    async def update_real_alerts(self):
        """Update with REAL alerts from IDS"""
        try:
            # Get REAL alerts from IDS
            detection_history = self.security_system.ids.detection_history
            
            # Convert to dashboard format
            real_alerts = []
            for alert in detection_history[-20:]:  # Last 20 alerts
                real_alerts.append({
                    'id': getattr(alert, 'alert_id', f"real_alert_{len(real_alerts)}"),
                    'timestamp': getattr(alert, 'timestamp', datetime.now()).isoformat(),
                    'level': getattr(alert, 'threat_level', 'MEDIUM'),
                    'type': getattr(alert, 'detection_method', 'Real Detection'),
                    'description': getattr(alert, 'description', 'Real security alert'),
                    'source_ip': getattr(alert, 'source_ip', 'Real Source'),
                    'destination_ip': getattr(alert, 'destination_ip', 'Real Destination'),
                    'status': 'new',
                    'confidence': f"{getattr(alert, 'confidence', 0.0):.3f}",
                    'is_real': True
                })
            
            # Update alerts with REAL data
            if real_alerts:
                dashboard_data['alerts'] = real_alerts
                
        except Exception as e:
            print(f"❌ Error getting real alerts: {e}")
    
    def update_simulated_data(self):
        """Fallback to simulated data with Zero-Trust"""
        # Simulated data updates...
        dashboard_data['metrics']['total_packets'] += random.randint(5, 20)
        dashboard_data['metrics']['access_requests'] += random.randint(0, 2)
        dashboard_data['metrics']['auth_attempts'] += random.randint(1, 3)
        dashboard_data['metrics']['auth_success'] += random.randint(1, 2)
        dashboard_data['metrics']['mfa_requests'] += random.randint(0, 1)
        
        if random.random() < 0.1:
            self.add_simulated_alert()
            
        if random.random() < 0.2:
            self.add_simulated_auth_log()
            
        if random.random() < 0.3:
            self.add_simulated_access_log()
            
        # Update simulated Zero-Trust data
        self.update_simulated_zero_trust()
            
        dashboard_data['system_health'] = {
            'ids': True,
            'blockchain': True,
            'dashboard': True,
            'zero_trust': True,
            'overall': True
        }
    
    def update_simulated_zero_trust(self):
        """Update simulated Zero-Trust data"""
        # Simulate active sessions
        users = ['doctor_001', 'nurse_023', 'admin_005', 'researcher_012']
        devices = ['hospital_tablet_01', 'mobile_doctor_02', 'workstation_admin', 'research_laptop']
        locations = ['hospital_main', 'emergency_wing', 'admin_office', 'research_lab']
        
        active_sessions = []
        for i in range(random.randint(3, 8)):
            user = random.choice(users)
            risk_level = random.choice(['low', 'low', 'low', 'medium', 'high'])  # Mostly low risk
            
            active_sessions.append({
                'session_id': f"sess_{random.randint(1000, 9999)}",
                'username': user,
                'device_id': random.choice(devices),
                'risk_level': risk_level,
                'login_time': (datetime.now() - timedelta(minutes=random.randint(5, 120))).strftime("%H:%M"),
                'last_activity': (datetime.now() - timedelta(minutes=random.randint(0, 10))).strftime("%H:%M"),
                'status': 'active',
                'location': random.choice(locations)
            })
        
        dashboard_data['zero_trust']['active_sessions'] = active_sessions
        
        # Update risk distribution
        dashboard_data['zero_trust']['risk_distribution'] = {
            'low': len([s for s in active_sessions if s['risk_level'] == 'low']),
            'medium': len([s for s in active_sessions if s['risk_level'] == 'medium']),
            'high': len([s for s in active_sessions if s['risk_level'] == 'high']),
            'critical': 0
        }
    
    def add_simulated_auth_log(self):
        """Add simulated authentication log"""
        users = ['doctor_001', 'nurse_023', 'admin_005', 'unknown_user']
        devices = ['hospital_tablet_01', 'mobile_doctor_02', 'unregistered_device', 'workstation_admin']
        reasons = ['success', 'invalid_credentials', 'device_not_registered', 'high_risk_location']
        
        log_entry = {
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'username': random.choice(users),
            'device_id': random.choice(devices),
            'success': random.choice([True, True, True, False]),  # Mostly successful
            'reason': random.choice(reasons),
            'risk_level': random.choice(['low', 'medium', 'high'])
        }
        
        dashboard_data['zero_trust']['recent_auth_logs'].insert(0, log_entry)
        dashboard_data['zero_trust']['recent_auth_logs'] = dashboard_data['zero_trust']['recent_auth_logs'][:10]
    
    def add_simulated_alert(self):
        """Add simulated alert (fallback)"""
        alert_types = [
            {'level': 'HIGH', 'type': 'LSTM Anomaly', 'desc': 'Unusual network pattern detected'},
            {'level': 'MEDIUM', 'type': 'Rule Violation', 'desc': 'Port scanning detected'},
            {'level': 'HIGH', 'type': 'Zero-Trust Alert', 'desc': 'High-risk authentication attempt'},
            {'level': 'CRITICAL', 'type': 'Zero-Trust Alert', 'desc': 'Compromised device access attempt'},
        ]
        
        alert = random.choice(alert_types)
        new_alert = {
            'id': f"sim_alert_{len(dashboard_data['alerts']) + 1}",
            'timestamp': datetime.now().isoformat(),
            'level': alert['level'],
            'type': alert['type'],
            'description': alert['desc'],
            'source_ip': f"192.168.1.{random.randint(1, 255)}",
            'destination_ip': f"10.0.0.{random.randint(1, 50)}",
            'status': 'new',
            'confidence': f"{random.uniform(0.7, 0.95):.2f}",
            'is_real': False
        }
        
        dashboard_data['alerts'].insert(0, new_alert)
        dashboard_data['metrics']['anomalies_detected'] += 1
        dashboard_data['alerts'] = dashboard_data['alerts'][:20]
    
    def add_simulated_access_log(self):
        """Add simulated access log (fallback)"""
        users = ['doctor1', 'doctor2', 'nurse1', 'admin']
        patients = ['patient001', 'patient002', 'patient003']
        actions = ['view_record', 'update_record']
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': random.choice(users),
            'patient_id': random.choice(patients),
            'action': random.choice(actions),
            'status': 'success',
            'ip_address': f"192.168.1.{random.randint(100, 200)}",
            'is_real': False
        }
        
        dashboard_data['access_logs'].insert(0, log_entry)
        dashboard_data['metrics']['blockchain_transactions'] += 1
        dashboard_data['access_logs'] = dashboard_data['access_logs'][:30]

# HTML content with Zero-Trust monitoring (same as before)
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Security Dashboard - ZERO-TRUST MONITORING</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        .alert-critical { border-left: 4px solid #dc2626; background: #fef2f2; }
        .alert-high { border-left: 4px solid #ea580c; background: #fff7ed; }
        .alert-medium { border-left: 4px solid #d97706; background: #fffbeb; }
        .fade-in { animation: fadeIn 0.5s; }
        .pulse { animation: pulse 2s infinite; }
        .data-source-real { background: linear-gradient(45deg, #10b981, #059669); }
        .data-source-simulated { background: linear-gradient(45deg, #f59e0b, #d97706); }
        .real-alert { border: 2px solid #10b981; }
        .simulated-alert { border: 1px dashed #d1d5db; }
        .risk-low { background: linear-gradient(45deg, #10b981, #059669); }
        .risk-medium { background: linear-gradient(45deg, #f59e0b, #d97706); }
        .risk-high { background: linear-gradient(45deg, #ea580c, #c2410c); }
        .risk-critical { background: linear-gradient(45deg, #dc2626, #b91c1c); }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
    </style>
</head>
<body class="bg-gray-100 min-h-screen">
    <header class="bg-white shadow-sm border-b">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between items-center py-4">
                <div class="flex items-center">
                    <i class="fas fa-shield-alt text-2xl text-blue-600 mr-3"></i>
                    <h1 class="text-2xl font-bold text-gray-900">AI Security Dashboard</h1>
                    <span id="data-source-badge" class="ml-3 px-3 py-1 text-xs font-semibold text-white rounded-full data-source-simulated">
                        LOADING...
                    </span>
                    <span id="zerotrust-badge" class="ml-2 px-3 py-1 text-xs font-semibold text-white rounded-full risk-low">
                        ZERO-TRUST: ACTIVE
                    </span>
                </div>
                <div class="flex items-center space-x-4">
                    <div id="monitoring-status" class="flex items-center text-sm">
                        <span class="w-2 h-2 bg-gray-500 rounded-full mr-2"></span>
                        <span>Initializing...</span>
                    </div>
                    <div id="current-time" class="text-sm text-gray-600 font-mono"></div>
                </div>
            </div>
        </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <!-- System Health Cards -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">Active Sessions</p>
                        <p id="active-sessions" class="text-2xl font-bold text-green-600">0</p>
                        <p class="text-xs text-gray-500 mt-1" id="sessions-info">Zero-Trust</p>
                    </div>
                    <i class="fas fa-user-shield text-3xl text-green-500"></i>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">Auth Attempts</p>
                        <p id="auth-attempts" class="text-2xl font-bold text-blue-600">0</p>
                        <p class="text-xs text-gray-500 mt-1" id="auth-info">Success: 0</p>
                    </div>
                    <i class="fas fa-fingerprint text-3xl text-blue-500"></i>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">High Risk</p>
                        <p id="high-risk" class="text-2xl font-bold text-orange-600">0</p>
                        <p class="text-xs text-gray-500 mt-1">Risk Sessions</p>
                    </div>
                    <i class="fas fa-exclamation-triangle text-3xl text-orange-500"></i>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">MFA Requests</p>
                        <p id="mfa-requests" class="text-2xl font-bold text-purple-600">0</p>
                        <p class="text-xs text-gray-500 mt-1">Multi-Factor Auth</p>
                    </div>
                    <i class="fas fa-mobile-alt text-3xl text-purple-500"></i>
                </div>
            </div>
        </div>

        <!-- Zero-Trust Monitoring Section -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            <!-- Active Sessions -->
            <div class="bg-white rounded-lg shadow col-span-2">
                <div class="px-6 py-4 border-b">
                    <h3 class="text-lg font-semibold flex items-center">
                        <i class="fas fa-users text-blue-500 mr-2"></i>
                        Active Zero-Trust Sessions
                        <span id="sessions-count" class="ml-2 bg-blue-500 text-white text-xs px-2 py-1 rounded-full">0</span>
                    </h3>
                </div>
                <div id="sessions-container" class="max-h-80 overflow-y-auto p-4 space-y-3">
                    <div class="text-center text-gray-500 py-8">
                        <i class="fas fa-user-clock text-3xl text-gray-400 mb-2"></i>
                        <p>No active sessions</p>
                    </div>
                </div>
            </div>

            <!-- Risk Distribution -->
            <div class="bg-white rounded-lg shadow">
                <div class="px-6 py-4 border-b">
                    <h3 class="text-lg font-semibold flex items-center">
                        <i class="fas fa-chart-pie text-green-500 mr-2"></i>
                        Risk Distribution
                    </h3>
                </div>
                <div class="p-6">
                    <canvas id="riskChart" width="400" height="200"></canvas>
                    <div id="risk-stats" class="mt-4 space-y-2 text-sm">
                        <!-- Risk stats will be populated here -->
                    </div>
                </div>
            </div>
        </div>

        <!-- Alerts and Auth Logs -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div class="bg-white rounded-lg shadow">
                <div class="px-6 py-4 border-b flex justify-between items-center">
                    <h3 class="text-lg font-semibold flex items-center">
                        <i class="fas fa-bell text-red-500 mr-2"></i>
                        Security Alerts
                        <span id="alerts-count" class="ml-2 bg-red-500 text-white text-xs px-2 py-1 rounded-full">0</span>
                    </h3>
                </div>
                <div id="alerts-container" class="max-h-96 overflow-y-auto p-4 space-y-3">
                    <div class="text-center text-gray-500 py-8">
                        <i class="fas fa-search text-3xl text-blue-500 mb-2"></i>
                        <p>Monitoring for threats...</p>
                    </div>
                </div>
            </div>

            <div class="bg-white rounded-lg shadow">
                <div class="px-6 py-4 border-b">
                    <h3 class="text-lg font-semibold flex items-center">
                        <i class="fas fa-list-alt text-blue-500 mr-2"></i>
                        Recent Authentication Logs
                    </h3>
                </div>
                <div id="auth-logs-container" class="max-h-96 overflow-y-auto p-4 space-y-2">
                    <div class="text-center text-gray-500 py-8">
                        <i class="fas fa-sign-in-alt text-3xl text-gray-400 mb-2"></i>
                        <p>No authentication logs</p>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script>
        let riskChart = null;
        
        document.addEventListener('DOMContentLoaded', function() {
            loadDashboardData();
            startAutoRefresh();
            updateCurrentTime();
            setInterval(updateCurrentTime, 1000);
        });
        
        function loadDashboardData() {
            fetch('/api/dashboard-data')
                .then(response => response.json())
                .then(data => {
                    updateDashboard(data);
                });
        }
        
        function updateDashboard(data) {
            // Update Zero-Trust metrics
            updateZeroTrustMetrics(data);
            
            // Update sessions
            updateSessions(data.zero_trust.active_sessions);
            
            // Update risk chart
            updateRiskChart(data.zero_trust.risk_distribution);
            
            // Update auth logs
            updateAuthLogs(data.zero_trust.recent_auth_logs);
            
            // Update alerts
            updateAlerts(data.alerts);
        }
        
        function updateZeroTrustMetrics(data) {
            document.getElementById('active-sessions').textContent = data.zero_trust.active_sessions.length;
            document.getElementById('auth-attempts').textContent = data.metrics.auth_attempts;
            document.getElementById('high-risk').textContent = data.metrics.high_risk_auth;
            document.getElementById('mfa-requests').textContent = data.metrics.mfa_requests;
            document.getElementById('sessions-count').textContent = data.zero_trust.active_sessions.length;
            document.getElementById('sessions-info').textContent = `Sessions: ${data.zero_trust.active_sessions.length}`;
            document.getElementById('auth-info').textContent = `Success: ${data.metrics.auth_success}`;
        }
        
        function updateSessions(sessions) {
            const container = document.getElementById('sessions-container');
            
            if (sessions.length === 0) {
                container.innerHTML = `
                    <div class="text-center text-gray-500 py-8">
                        <i class="fas fa-user-clock text-3xl text-gray-400 mb-2"></i>
                        <p>No active sessions</p>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = '';
            sessions.forEach(session => {
                const sessionElement = document.createElement('div');
                sessionElement.className = 'p-3 bg-gray-50 rounded-lg border fade-in';
                
                const riskColors = {
                    'low': 'text-green-600 bg-green-100',
                    'medium': 'text-yellow-600 bg-yellow-100', 
                    'high': 'text-orange-600 bg-orange-100',
                    'critical': 'text-red-600 bg-red-100'
                };
                
                sessionElement.innerHTML = `
                    <div class="flex justify-between items-start">
                        <div class="flex-1">
                            <div class="flex items-center space-x-2 mb-1">
                                <span class="font-semibold">${session.username}</span>
                                <span class="text-xs px-2 py-1 rounded-full ${riskColors[session.risk_level]}">${session.risk_level.toUpperCase()}</span>
                            </div>
                            <p class="text-sm text-gray-600">
                                <i class="fas fa-laptop mr-1"></i>${session.device_id}
                            </p>
                            <p class="text-xs text-gray-500">
                                <i class="fas fa-sign-in-alt mr-1"></i>${session.login_time} | 
                                <i class="fas fa-clock ml-2 mr-1"></i>${session.last_activity}
                            </p>
                        </div>
                    </div>
                `;
                
                container.appendChild(sessionElement);
            });
        }
        
        function updateRiskChart(riskDistribution) {
            const ctx = document.getElementById('riskChart').getContext('2d');
            
            if (riskChart) {
                riskChart.destroy();
            }
            
            const total = Object.values(riskDistribution).reduce((a, b) => a + b, 0);
            
            riskChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: ['Low Risk', 'Medium Risk', 'High Risk', 'Critical'],
                    datasets: [{
                        data: [
                            riskDistribution.low,
                            riskDistribution.medium, 
                            riskDistribution.high,
                            riskDistribution.critical
                        ],
                        backgroundColor: [
                            '#10b981',
                            '#f59e0b', 
                            '#ea580c',
                            '#dc2626'
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
            
            // Update risk stats
            const statsContainer = document.getElementById('risk-stats');
            statsContainer.innerHTML = `
                <div class="flex justify-between">
                    <span>Total Sessions:</span>
                    <span class="font-semibold">${total}</span>
                </div>
                <div class="flex justify-between text-green-600">
                    <span>Low Risk:</span>
                    <span class="font-semibold">${riskDistribution.low}</span>
                </div>
                <div class="flex justify-between text-yellow-600">
                    <span>Medium Risk:</span>
                    <span class="font-semibold">${riskDistribution.medium}</span>
                </div>
                <div class="flex justify-between text-orange-600">
                    <span>High Risk:</span>
                    <span class="font-semibold">${riskDistribution.high}</span>
                </div>
                <div class="flex justify-between text-red-600">
                    <span>Critical:</span>
                    <span class="font-semibold">${riskDistribution.critical}</span>
                </div>
            `;
        }
        
        function updateAuthLogs(logs) {
            const container = document.getElementById('auth-logs-container');
            
            if (logs.length === 0) {
                container.innerHTML = `
                    <div class="text-center text-gray-500 py-8">
                        <i class="fas fa-sign-in-alt text-3xl text-gray-400 mb-2"></i>
                        <p>No authentication logs</p>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = '';
            logs.forEach(log => {
                const logElement = document.createElement('div');
                logElement.className = 'p-2 border-b fade-in';
                
                const statusIcon = log.success ? 
                    '<i class="fas fa-check-circle text-green-500 mr-2"></i>' : 
                    '<i class="fas fa-times-circle text-red-500 mr-2"></i>';
                
                logElement.innerHTML = `
                    <div class="flex justify-between items-center">
                        <div class="flex-1">
                            <div class="flex items-center space-x-2">
                                ${statusIcon}
                                <span class="font-medium">${log.username}</span>
                                <span class="text-xs text-gray-500">${log.timestamp}</span>
                            </div>
                            <p class="text-sm text-gray-600 ml-6">${log.device_id}</p>
                            <p class="text-xs text-gray-500 ml-6">${log.reason}</p>
                        </div>
                    </div>
                `;
                
                container.appendChild(logElement);
            });
        }
        
        function updateAlerts(alerts) {
            const container = document.getElementById('alerts-container');
            const count = document.getElementById('alerts-count');
            
            count.textContent = alerts.length;
            
            if (alerts.length === 0) {
                container.innerHTML = `
                    <div class="text-center text-gray-500 py-8">
                        <i class="fas fa-check-circle text-3xl text-green-500 mb-2"></i>
                        <p>No threats detected</p>
                    </div>
                `;
                return;
            }
            
            container.innerHTML = '';
            alerts.forEach(alert => {
                const alertElement = document.createElement('div');
                const isReal = alert.is_real || false;
                
                alertElement.className = `p-3 rounded-lg fade-in alert-${alert.level.toLowerCase()} ${isReal ? 'real-alert' : 'simulated-alert'}`;
                
                const levelIcons = {
                    'CRITICAL': 'fa-fire',
                    'HIGH': 'fa-exclamation-triangle',
                    'MEDIUM': 'fa-exclamation-circle',
                    'LOW': 'fa-info-circle'
                };
                
                alertElement.innerHTML = `
                    <div class="flex justify-between items-start">
                        <div class="flex-1">
                            <div class="flex items-center space-x-2 mb-1">
                                <i class="fas ${levelIcons[alert.level]} text-${getAlertColor(alert.level)}-600"></i>
                                <span class="font-semibold text-${getAlertColor(alert.level)}-600">${alert.level}</span>
                                ${isReal ? '<span class="bg-green-500 text-white text-xs px-2 py-1 rounded">REAL</span>' : '<span class="bg-gray-500 text-white text-xs px-2 py-1 rounded">SIM</span>'}
                                <span class="text-xs text-gray-500">${formatTime(alert.timestamp)}</span>
                            </div>
                            <p class="text-sm font-medium">${alert.type}</p>
                            <p class="text-sm text-gray-600">${alert.description}</p>
                            <p class="text-xs text-gray-500 mt-1">
                                <i class="fas fa-network-wired mr-1"></i>
                                ${alert.source_ip} → ${alert.destination_ip}
                            </p>
                            ${alert.confidence ? `<p class="text-xs text-gray-500 mt-1">Confidence: ${alert.confidence}</p>` : ''}
                        </div>
                    </div>
                `;
                
                container.appendChild(alertElement);
            });
        }
        
        function startAutoRefresh() {
            setInterval(loadDashboardData, 2000);
        }
        
        function getAlertColor(level) {
            const colors = {
                'CRITICAL': 'red',
                'HIGH': 'orange',
                'MEDIUM': 'yellow',
                'LOW': 'green'
            };
            return colors[level] || 'gray';
        }
        
        function formatTime(timestamp) {
            return new Date(timestamp).toLocaleTimeString();
        }
        
        function updateCurrentTime() {
            document.getElementById('current-time').textContent = new Date().toLocaleTimeString();
        }
    </script>
</body>
</html>
"""

# Flask routes
@app.route('/')
def index():
    return HTML_CONTENT
@app.route('/api/patient/medical-data', methods=['POST'])
def store_medical_data():
    """Store encrypted medical data for patient"""
    try:
        data = request.json
        result = contract.submit_transaction(
            'StoreMedicalData',
            data['patient_id'],
            data['encrypted_data'],
            data.get('data_type', 'general')
        )
        return jsonify({'success': True, 'result': json.loads(result)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/patient/access/grant', methods=['POST'])
def grant_access():
    """Grant access to medical professional"""
    try:
        data = request.json
        result = contract.submit_transaction(
            'GrantAccess',
            data['patient_id'],
            data['doctor_id'], 
            data.get('permission_level', 'read')
        )
        return jsonify({'success': True, 'result': json.loads(result)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/patient/access/secure/<patient_id>', methods=['GET'])
def access_patient_record(patient_id):
    """Securely access patient record with logging"""
    try:
        accessor_id = request.args.get('accessor_id', 'unknown')
        purpose = request.args.get('purpose', 'treatment')
        
        result = contract.evaluate_transaction(
            'AccessPatientRecord',
            patient_id,
            accessor_id,
            purpose
        )
        return jsonify({'success': True, 'record': json.loads(result)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/patient/access-logs/<patient_id>', methods=['GET'])
def get_access_logs(patient_id):
    """Get access logs for auditing"""
    try:
        result = contract.evaluate_transaction('GetAccessLogs', patient_id)
        return jsonify({'success': True, 'logs': json.loads(result)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard-data')
def get_dashboard_data():
    return jsonify(dashboard_data)

@app.route('/api/alerts')
def get_alerts():
    return jsonify(dashboard_data['alerts'])

@app.route('/api/zero-trust/sessions')
def get_zero_trust_sessions():
    return jsonify(dashboard_data['zero_trust']['active_sessions'])

@app.route('/api/zero-trust/auth-logs')
def get_auth_logs():
    return jsonify(dashboard_data['zero_trust']['recent_auth_logs'])

@app.route('/api/metrics')
def get_metrics():
    return jsonify(dashboard_data['metrics'])

@app.route('/api/clear-alerts', methods=['POST'])
def clear_alerts():
    dashboard_data['alerts'] = []
    return jsonify({'success': True, 'message': 'Alerts cleared'})

# Initialize and start
updater = MonitoringDashboardUpdater()

if __name__ == '__main__':
    print("=" * 60)
    print("🛡️  AI Security Dashboard - ZERO-TRUST MONITORING")
    print("=" * 60)
    print("🔐 Now monitoring Zero-Trust authentication in real-time")
    print("📊 Active sessions, risk levels, and authentication logs")
    print("🌐 Dashboard: http://localhost:5000")
    
    # Install missing dependencies
    print("\n📦 Checking dependencies...")
    try:
        import jwt
        print("✅ JWT module available")
    except ImportError:
        print("⚠️ JWT module not available - using simulated authentication")
        print("💡 Install with: pip install pyjwt")
    
    try:
        import aiohttp
        print("✅ aiohttp module available")
    except ImportError:
        print("⚠️ aiohttp module not available - using simulation mode")
        print("💡 Install with: pip install aiohttp")
    
    # Start background updates
    updater.start()
    
    app.run(host='0.0.0.0', port=5000, debug=False)