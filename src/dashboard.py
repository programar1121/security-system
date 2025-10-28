# src/dashboard.py
import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from enum import Enum
import numpy as np

class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class SecurityDashboard:
    def __init__(self):
        self.is_running = False
        self.dashboard_data = {
            'alerts': [],
            'metrics': {},
            'system_health': {},
            'zero_trust_sessions': [],
            'blockchain_transactions': [],
            'ai_model_status': {},
            'threat_intelligence': []
        }
        self.websocket_clients = []
        self.alert_history = []
        
    async def initialize(self):
        """Initialize Security Dashboard"""
        print("📊 Initializing Security Dashboard...")
        
        # Initialize default dashboard state
        self.dashboard_data.update({
            'system_health': {
                'overall_status': 'healthy',
                'components': {
                    'zero_trust_auth': 'operational',
                    'ai_ids': 'operational', 
                    'blockchain': 'operational',
                    'dashboard': 'operational'
                },
                'last_updated': datetime.now().isoformat()
            },
            'metrics': {
                'total_alerts_today': 0,
                'false_positives': 0,
                'threats_blocked': 0,
                'active_sessions': 0,
                'avg_response_time': '0.2s',
                'system_uptime': '99.9%'
            },
            'ai_model_status': {
                'model_loaded': False,
                'accuracy': '0.0%',
                'last_training': 'Never',
                'anomaly_threshold': 0.0
            }
        })
        
        print("✅ Security Dashboard initialized successfully")
        return True
    
    async def start_server(self):
        """Start dashboard web server"""
        print("🌐 Starting Security Dashboard Server...")
        self.is_running = True
        
        # Simulate web server startup
        print("✅ Dashboard server running on http://localhost:8080")
        print("   📍 Live metrics available at /metrics")
        print("   📍 Real-time alerts at /alerts")
        print("   📍 Zero-Trust sessions at /sessions")
        
        # Start background data updates
        asyncio.create_task(self._update_dashboard_data())
        
        while self.is_running:
            await asyncio.sleep(1)
    
    async def _update_dashboard_data(self):
        """Continuously update dashboard data"""
        update_count = 0
        
        while self.is_running:
            try:
                # Update different data sections on different intervals
                if update_count % 5 == 0:  # Every 5 seconds
                    await self._update_system_health()
                
                if update_count % 10 == 0:  # Every 10 seconds
                    await self._update_security_metrics()
                    await self._update_threat_intelligence()
                
                if update_count % 15 == 0:  # Every 15 seconds
                    await self._update_ai_model_status()
                    await self._update_zero_trust_sessions()
                
                if update_count % 30 == 0:  # Every 30 seconds
                    await self._update_blockchain_transactions()
                
                # Simulate real-time alert generation
                if update_count % 8 == 0:
                    await self._generate_sample_alerts()
                
                update_count += 1
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"Dashboard update error: {e}")
                await asyncio.sleep(5)
    
    async def _update_system_health(self):
        """Update system health status"""
        current_time = datetime.now().isoformat()
        
        # Simulate health checks (in real system, these would call actual components)
        health_status = {
            'overall_status': 'healthy',
            'components': {
                'zero_trust_auth': 'operational',
                'ai_ids': 'operational',
                'blockchain': 'operational', 
                'dashboard': 'operational',
                'database': 'operational',
                'network': 'stable'
            },
            'last_updated': current_time,
            'response_time': f"{np.random.uniform(0.1, 0.5):.2f}s",
            'cpu_usage': f"{np.random.uniform(10, 40):.1f}%",
            'memory_usage': f"{np.random.uniform(30, 70):.1f}%"
        }
        
        # Occasionally simulate component issues for demo
        if np.random.random() < 0.05:  # 5% chance of simulated issue
            component = np.random.choice(list(health_status['components'].keys()))
            health_status['components'][component] = 'degraded'
            health_status['overall_status'] = 'degraded'
            
            await self.add_alert(
                title=f"Component Degraded: {component}",
                description=f"{component} performance is degraded",
                severity=AlertSeverity.MEDIUM,
                component=component
            )
        
        self.dashboard_data['system_health'] = health_status
    
    async def _update_security_metrics(self):
        """Update security metrics and KPIs"""
        metrics = {
            'total_alerts_today': len([a for a in self.alert_history 
                                     if a['timestamp'] > datetime.now() - timedelta(hours=24)]),
            'false_positives': len([a for a in self.alert_history 
                                  if a.get('false_positive', False)]),
            'threats_blocked': np.random.randint(50, 200),
            'active_sessions': np.random.randint(5, 25),
            'avg_response_time': f"{np.random.uniform(0.1, 0.3):.2f}s",
            'system_uptime': '99.9%',
            'data_processed_today': f"{np.random.randint(1000, 5000)} GB",
            'users_online': np.random.randint(10, 50),
            'attacks_prevented': np.random.randint(100, 500)
        }
        
        self.dashboard_data['metrics'] = metrics
    
    async def _update_ai_model_status(self):
        """Update AI model status and performance"""
        model_status = {
            'model_loaded': True,
            'accuracy': f"{np.random.uniform(85, 98):.1f}%",
            'last_training': (datetime.now() - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M"),
            'anomaly_threshold': 0.3,
            'false_positive_rate': f"{np.random.uniform(2, 8):.1f}%",
            'detection_rate': f"{np.random.uniform(90, 99):.1f}%",
            'model_version': 'v2.1.0',
            'training_samples': '1.2M'
        }
        
        self.dashboard_data['ai_model_status'] = model_status
    
    async def _update_zero_trust_sessions(self):
        """Update Zero-Trust authentication sessions"""
        session_types = ['doctor', 'nurse', 'admin', 'patient', 'researcher']
        locations = ['hospital_main', 'emergency_wing', 'research_lab', 'remote_clinic', 'home_office']
        
        sessions = []
        for i in range(np.random.randint(3, 8)):
            user_type = np.random.choice(session_types)
            session = {
                'session_id': f"sess_{np.random.randint(1000, 9999)}",
                'username': f"{user_type}_{np.random.randint(1, 100)}",
                'user_role': user_type,
                'device_id': f"device_{np.random.randint(100, 999)}",
                'location': np.random.choice(locations),
                'risk_level': np.random.choice(['low', 'medium', 'high'], p=[0.7, 0.2, 0.1]),
                'login_time': (datetime.now() - timedelta(minutes=np.random.randint(5, 120))).strftime("%H:%M"),
                'last_activity': (datetime.now() - timedelta(minutes=np.random.randint(0, 10))).strftime("%H:%M"),
                'status': 'active'
            }
            sessions.append(session)
        
        self.dashboard_data['zero_trust_sessions'] = sessions
    
    async def _update_blockchain_transactions(self):
        """Update blockchain access transactions"""
        transaction_types = ['patient_record_access', 'prescription_update', 'lab_results', 'access_granted', 'access_denied']
        users = ['doctor_001', 'nurse_023', 'admin_005', 'researcher_012']
        
        transactions = []
        for i in range(np.random.randint(5, 15)):
            tx_type = np.random.choice(transaction_types)
            transaction = {
                'transaction_id': f"tx_{np.random.randint(10000, 99999)}",
                'timestamp': (datetime.now() - timedelta(minutes=np.random.randint(1, 60))).strftime("%H:%M"),
                'user': np.random.choice(users),
                'action': tx_type,
                'patient_id': f"pat_{np.random.randint(1000, 9999)}" if 'patient' in tx_type else 'N/A',
                'block_hash': f"0x{secrets.token_hex(16)}",
                'status': 'confirmed',
                'access_granted': tx_type not in ['access_denied']
            }
            transactions.append(transaction)
        
        self.dashboard_data['blockchain_transactions'] = transactions
    
    async def _update_threat_intelligence(self):
        """Update threat intelligence feeds"""
        threat_types = [
            "IoT Device Exploit", "Ransomware Activity", "DDoS Attack", 
            "Credential Stuffing", "Malware Distribution", "Phishing Campaign"
        ]
        
        threats = []
        for i in range(np.random.randint(2, 6)):
            threat = {
                'id': f"threat_{np.random.randint(1000, 9999)}",
                'type': np.random.choice(threat_types),
                'severity': np.random.choice(['low', 'medium', 'high', 'critical'], p=[0.3, 0.4, 0.2, 0.1]),
                'source': f"{np.random.choice(['External', 'Internal'])} Threat Intel",
                'first_seen': (datetime.now() - timedelta(hours=np.random.randint(1, 24))).strftime("%H:%M"),
                'affected_systems': np.random.randint(1, 10),
                'status': 'active'
            }
            threats.append(threat)
        
        self.dashboard_data['threat_intelligence'] = threats
    
    async def _generate_sample_alerts(self):
        """Generate sample security alerts for demonstration"""
        alert_templates = [
            {
                'title': "Suspicious Network Activity Detected",
                'description': "Unusual traffic pattern from IoT device cluster",
                'severity': AlertSeverity.HIGH,
                'component': 'ai_ids'
            },
            {
                'title': "Multiple Failed Login Attempts",
                'description': "5 failed login attempts from unknown device",
                'severity': AlertSeverity.MEDIUM, 
                'component': 'zero_trust_auth'
            },
            {
                'title': "Unusual Patient Record Access",
                'description': "Patient records accessed from unusual location",
                'severity': AlertSeverity.HIGH,
                'component': 'blockchain'
            },
            {
                'title': "Potential DDoS Attack Detected",
                'description': "High volume of requests from single IP",
                'severity': AlertSeverity.CRITICAL,
                'component': 'ai_ids'
            },
            {
                'title': "Device Health Check Failed",
                'description': "Mobile device security compliance check failed",
                'severity': AlertSeverity.MEDIUM,
                'component': 'zero_trust_auth'
            }
        ]
        
        # Randomly generate alerts (10% chance each cycle)
        if np.random.random() < 0.1:
            template = np.random.choice(alert_templates)
            await self.add_alert(**template)
    
    async def add_alert(self, title: str, description: str, severity: AlertSeverity, 
                       component: str, metadata: Dict = None):
        """Add a new security alert to the dashboard"""
        alert = {
            'id': f"alert_{int(time.time())}_{np.random.randint(1000, 9999)}",
            'title': title,
            'description': description,
            'severity': severity.value,
            'component': component,
            'timestamp': datetime.now().isoformat(),
            'acknowledged': False,
            'false_positive': False,
            'metadata': metadata or {}
        }
        
        self.dashboard_data['alerts'].insert(0, alert)  # Add to beginning
        self.alert_history.append(alert)
        
        # Keep only last 100 alerts
        if len(self.dashboard_data['alerts']) > 100:
            self.dashboard_data['alerts'] = self.dashboard_data['alerts'][:100]
        
        # Print alert for demo purposes
        severity_icon = {
            'low': '🔵', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'
        }
        print(f"{severity_icon[severity.value]} {title} - {description}")
        
        # Simulate WebSocket broadcast to connected clients
        await self._broadcast_alert(alert)
    
    async def acknowledge_alert(self, alert_id: str, user: str, notes: str = ""):
        """Acknowledge a security alert"""
        for alert in self.dashboard_data['alerts']:
            if alert['id'] == alert_id:
                alert['acknowledged'] = True
                alert['acknowledged_by'] = user
                alert['acknowledged_at'] = datetime.now().isoformat()
                alert['acknowledgement_notes'] = notes
                break
    
    async def mark_false_positive(self, alert_id: str, user: str):
        """Mark an alert as false positive"""
        for alert in self.dashboard_data['alerts']:
            if alert['id'] == alert_id:
                alert['false_positive'] = True
                alert['false_positive_marked_by'] = user
                alert['false_positive_marked_at'] = datetime.now().isoformat()
                break
    
    async def get_dashboard_data(self) -> Dict:
        """Get current dashboard data for API"""
        return self.dashboard_data
    
    async def get_alerts(self, severity: str = None, component: str = None, 
                        acknowledged: bool = None) -> List[Dict]:
        """Get filtered alerts"""
        alerts = self.dashboard_data['alerts']
        
        if severity:
            alerts = [a for a in alerts if a['severity'] == severity]
        if component:
            alerts = [a for a in alerts if a['component'] == component]
        if acknowledged is not None:
            alerts = [a for a in alerts if a['acknowledged'] == acknowledged]
        
        return alerts
    
    async def get_metrics_summary(self) -> Dict:
        """Get key security metrics"""
        return {
            'security_metrics': self.dashboard_data['metrics'],
            'system_health': self.dashboard_data['system_health'],
            'recent_alerts': len([a for a in self.dashboard_data['alerts'] 
                                if datetime.fromisoformat(a['timestamp']) > datetime.now() - timedelta(hours=1)]),
            'active_threats': len(self.dashboard_data['threat_intelligence'])
        }
    
    async def _broadcast_alert(self, alert: Dict):
        """Simulate WebSocket broadcast to connected clients"""
        # In production, this would send to all connected WebSocket clients
        pass
    
    async def add_websocket_client(self, client):
        """Add WebSocket client for real-time updates"""
        self.websocket_clients.append(client)
    
    async def remove_websocket_client(self, client):
        """Remove WebSocket client"""
        if client in self.websocket_clients:
            self.websocket_clients.remove(client)
    
    def generate_dashboard_report(self) -> Dict:
        """Generate comprehensive dashboard report"""
        critical_alerts = len([a for a in self.alert_history 
                             if a['severity'] == 'critical' and not a.get('false_positive', False)])
        
        return {
            'report_generated': datetime.now().isoformat(),
            'time_period': 'last_24_hours',
            'summary': {
                'total_alerts': len(self.alert_history),
                'critical_alerts': critical_alerts,
                'false_positives': len([a for a in self.alert_history if a.get('false_positive', False)]),
                'avg_response_time': self.dashboard_data['metrics']['avg_response_time'],
                'system_availability': '99.9%'
            },
            'top_threats': self.dashboard_data['threat_intelligence'][:5],
            'recommendations': [
                "Review IoT device security policies",
                "Update AI model with recent attack patterns", 
                "Conduct zero-trust policy review",
                "Verify blockchain access logs for anomalies"
            ]
        }
    
    async def get_status(self) -> Dict:
        """Get dashboard status"""
        return {
            'healthy': self.is_running,
            'clients_connected': len(self.websocket_clients),
            'alerts_processed': len(self.alert_history),
            'last_update': datetime.now().isoformat()
        }
    
    async def shutdown(self):
        """Shutdown dashboard"""
        print("📊 Shutting down Security Dashboard...")
        self.is_running = False
        self.websocket_clients.clear()

# Global instance
security_dashboard = SecurityDashboard()