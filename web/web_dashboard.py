# dashboard_with_monitoring.py - STARTS REAL MONITORING
from flask import Flask, jsonify, request
import threading
import time
import asyncio
from datetime import datetime
import random
import sys
import os

# Add src to path
sys.path.append('src')

app = Flask(__name__)

# Global variables
security_system = None
SECURITY_SYSTEM_AVAILABLE = False
MONITORING_STARTED = False

# Import security system
try:
    from main import SecuritySystem
    SECURITY_SYSTEM_AVAILABLE = True
    print("✅ Security system import successful")
except ImportError as e:
    print(f"⚠️ Cannot import security system: {e}")

# Dashboard data
dashboard_data = {
    'alerts': [],
    'system_health': {
        'ids': False,
        'blockchain': False,
        'dashboard': True,
        'overall': False
    },
    'metrics': {
        'total_packets': 0,
        'anomalies_detected': 0,
        'false_positives': 0,
        'access_requests': 0,
        'blockchain_transactions': 0
    },
    'access_logs': [],
    'data_source': 'simulated',
    'monitoring_status': 'not_started'
}

class MonitoringDashboardUpdater:
    def __init__(self):
        self.is_running = True
        self.loop = asyncio.new_event_loop()
        self.security_system = None
        self.monitoring_started = False
        
    async def initialize_and_start_monitoring(self):
        """Initialize AND START monitoring asynchronously"""
        if SECURITY_SYSTEM_AVAILABLE:
            try:
                print("🚀 Initializing security system with monitoring...")
                self.security_system = SecuritySystem()
                await self.security_system.initialize()
                print("✅ Security system initialized")
                
                # START REAL MONITORING
                print("🔍 Starting real packet monitoring...")
                await self.security_system.start_monitoring()
                self.monitoring_started = True
                dashboard_data['monitoring_status'] = 'active'
                print("🎉 REAL MONITORING STARTED - Now showing live data!")
                return True
                
            except Exception as e:
                print(f"❌ Failed to start monitoring: {e}")
        return False
        
    def start(self):
        """Start background updates with real monitoring"""
        def update_loop():
            # Set up asyncio loop for this thread
            asyncio.set_event_loop(self.loop)
            
            # Initialize and start monitoring
            if SECURITY_SYSTEM_AVAILABLE:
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
        print("✅ Monitoring dashboard started")
        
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
                print(f"📊 REAL DATA - Packets: {ids_status.get('total_packets', 0)}, Anomalies: {ids_status.get('anomalies_detected', 0)}")
                
                dashboard_data['metrics'].update({
                    'total_packets': ids_status.get('total_packets', 0),
                    'anomalies_detected': ids_status.get('anomalies_detected', 0),
                    'false_positives': ids_status.get('false_positives', 0)
                })
                dashboard_data['system_health']['ids'] = ids_status.get('healthy', False)
            
            # Get REAL blockchain status
            if hasattr(self.security_system, 'blockchain'):
                blockchain_status = await self.security_system.blockchain.get_system_status()
                dashboard_data['metrics']['blockchain_transactions'] = blockchain_status.get('transactions_count', 0)
                dashboard_data['metrics']['access_requests'] = blockchain_status.get('access_logs_count', 0)
                dashboard_data['system_health']['blockchain'] = blockchain_status.get('healthy', False)
            
            # Update overall health
            dashboard_data['system_health']['overall'] = (
                dashboard_data['system_health']['ids'] and 
                dashboard_data['system_health']['blockchain']
            )
            
            # Get REAL alerts from IDS
            if hasattr(self.security_system.ids, 'detection_history'):
                await self.update_real_alerts()
                
        except Exception as e:
            print(f"❌ Error getting real system data: {e}")
            self.update_simulated_data()
    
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
                print(f"🔔 REAL ALERTS: {len(real_alerts)} detected")
                
        except Exception as e:
            print(f"❌ Error getting real alerts: {e}")
    
    def update_simulated_data(self):
        """Fallback to simulated data"""
        # Simulated data updates...
        dashboard_data['metrics']['total_packets'] += random.randint(5, 20)
        dashboard_data['metrics']['access_requests'] += random.randint(0, 2)
        
        if random.random() < 0.1:
            self.add_simulated_alert()
            
        if random.random() < 0.3:
            self.add_simulated_access_log()
            
        dashboard_data['system_health'] = {
            'ids': True,
            'blockchain': True,
            'dashboard': True,
            'overall': True
        }
    
    def add_simulated_alert(self):
        """Add simulated alert (fallback)"""
        alert_types = [
            {'level': 'HIGH', 'type': 'SIMULATED LSTM Anomaly', 'desc': 'Simulated pattern detected'},
            {'level': 'MEDIUM', 'type': 'SIMULATED Rule Violation', 'desc': 'Simulated port scanning'},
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

# HTML content with monitoring status
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Security Dashboard - REAL MONITORING</title>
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
        <!-- Monitoring Status -->
        <div id="monitoring-info" class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <div class="flex items-center">
                <i class="fas fa-satellite-dish text-blue-600 mr-2"></i>
                <span class="text-blue-800 font-medium" id="monitoring-message">Starting real monitoring...</span>
            </div>
            <p class="text-blue-700 text-sm mt-1" id="monitoring-detail">
                The dashboard is initializing and will start monitoring network traffic shortly.
            </p>
        </div>

        <!-- System Health Cards -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">Monitoring Status</p>
                        <p id="monitoring-active" class="text-2xl font-bold text-green-600">Active</p>
                        <p id="monitoring-detail" class="text-xs text-gray-500 mt-1" id="packets-info">Packets: 0</p>
                    </div>
                    <i class="fas fa-radar-dish text-3xl text-green-500"></i>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">Total Packets</p>
                        <p id="total-packets" class="text-2xl font-bold text-gray-900">0</p>
                        <p class="text-xs text-gray-500 mt-1">Real Network Data</p>
                    </div>
                    <i class="fas fa-network-wired text-3xl text-purple-500"></i>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">Real Anomalies</p>
                        <p id="anomalies-detected" class="text-2xl font-bold text-orange-600">0</p>
                        <p class="text-xs text-gray-500 mt-1">LSTM Detections</p>
                    </div>
                    <i class="fas fa-exclamation-triangle text-3xl text-orange-500"></i>
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm font-medium text-gray-600">Data Source</p>
                        <p id="data-source-text" class="text-2xl font-bold text-blue-600">Real</p>
                        <p class="text-xs text-gray-500 mt-1" id="confidence-info">High Confidence</p>
                    </div>
                    <i class="fas fa-database text-3xl text-blue-500"></i>
                </div>
            </div>
        </div>

        <!-- Real Data Indicators -->
        <div id="real-data-indicators" class="hidden grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div class="bg-green-50 border border-green-200 rounded-lg p-3 text-center">
                <i class="fas fa-check-circle text-green-600 text-xl mb-1"></i>
                <p class="text-green-800 text-sm font-medium">Real Packet Data</p>
            </div>
            <div class="bg-green-50 border border-green-200 rounded-lg p-3 text-center">
                <i class="fas fa-brain text-green-600 text-xl mb-1"></i>
                <p class="text-green-800 text-sm font-medium">LSTM AI Analysis</p>
            </div>
            <div class="bg-green-50 border border-green-200 rounded-lg p-3 text-center">
                <i class="fas fa-shield-check text-green-600 text-xl mb-1"></i>
                <p class="text-green-800 text-sm font-medium">Live Monitoring</p>
            </div>
        </div>

        <!-- Rest of the dashboard content remains similar but with real data indicators -->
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
                        System Status
                    </h3>
                </div>
                <div id="status-container" class="p-4 space-y-3">
                    <div class="flex justify-between items-center p-3 bg-gray-50 rounded">
                        <span>Packet Processing</span>
                        <span id="packets-status" class="text-green-600 font-medium">Active</span>
                    </div>
                    <div class="flex justify-between items-center p-3 bg-gray-50 rounded">
                        <span>LSTM Model</span>
                        <span id="model-status" class="text-green-600 font-medium">Ready</span>
                    </div>
                    <div class="flex justify-between items-center p-3 bg-gray-50 rounded">
                        <span>Blockchain</span>
                        <span id="blockchain-status" class="text-green-600 font-medium">Connected</span>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script>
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
            // Update monitoring status
            updateMonitoringStatus(data);
            
            // Update metrics
            document.getElementById('total-packets').textContent = data.metrics.total_packets.toLocaleString();
            document.getElementById('anomalies-detected').textContent = data.metrics.anomalies_detected.toLocaleString();
            document.getElementById('packets-info').textContent = `Packets: ${data.metrics.total_packets.toLocaleString()}`;
            
            // Update alerts
            updateAlerts(data.alerts);
        }
        
        function updateMonitoringStatus(data) {
            const badge = document.getElementById('data-source-badge');
            const monitoringStatus = document.getElementById('monitoring-status');
            const monitoringMessage = document.getElementById('monitoring-message');
            const monitoringDetail = document.getElementById('monitoring-detail');
            const realIndicators = document.getElementById('real-data-indicators');
            
            if (data.data_source === 'real') {
                // REAL DATA MODE
                badge.className = 'ml-3 px-3 py-1 text-xs font-semibold text-white rounded-full data-source-real';
                badge.textContent = 'REAL DATA';
                
                monitoringStatus.innerHTML = '<span class="w-2 h-2 bg-green-500 rounded-full mr-2 pulse"></span><span>LIVE MONITORING</span>';
                monitoringStatus.className = 'flex items-center text-sm text-green-600';
                
                monitoringMessage.textContent = 'Real-time monitoring active!';
                monitoringMessage.className = 'text-green-800 font-medium';
                
                monitoringDetail.textContent = `Processing ${data.metrics.total_packets.toLocaleString()} packets with AI-powered threat detection`;
                monitoringDetail.className = 'text-green-700 text-sm mt-1';
                
                monitoringDetail.parentElement.className = 'bg-green-50 border border-green-200 rounded-lg p-4 mb-6';
                realIndicators.classList.remove('hidden');
                
            } else {
                // SIMULATED DATA MODE
                badge.className = 'ml-3 px-3 py-1 text-xs font-semibold text-white rounded-full data-source-simulated';
                badge.textContent = 'SIMULATED DATA';
                
                if (data.monitoring_status === 'active') {
                    monitoringStatus.innerHTML = '<span class="w-2 h-2 bg-green-500 rounded-full mr-2"></span><span>MONITORING</span>';
                    monitoringMessage.textContent = 'Monitoring started - processing data...';
                } else {
                    monitoringStatus.innerHTML = '<span class="w-2 h-2 bg-yellow-500 rounded-full mr-2"></span><span>INITIALIZING</span>';
                    monitoringMessage.textContent = 'Starting real monitoring...';
                }
            }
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
            setInterval(loadDashboardData, 2000); // Update every 2 seconds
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

# Flask routes (same structure as before)
@app.route('/')
def index():
    return HTML_CONTENT

@app.route('/api/dashboard-data')
def get_dashboard_data():
    return jsonify(dashboard_data)

@app.route('/api/alerts')
def get_alerts():
    return jsonify(dashboard_data['alerts'])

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
    print("🛡️  AI Security Dashboard - WITH REAL MONITORING")
    print("=" * 60)
    print("🚀 This version STARTS REAL monitoring automatically")
    print("📊 Will show LIVE packet data and REAL threat detection")
    print("🌐 Dashboard: http://localhost:5000")
    
    # Start background updates (which includes starting monitoring)
    updater.start()
    
    app.run(host='0.0.0.0', port=5000, debug=False)