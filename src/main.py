# src/main.py - UPDATED WITH ZERO-TRUST
import asyncio
import signal
import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ids_system import EnhancedIntrusionDetectionSystem
from blockchain import BlockchainAccessSystem
from dashboard import SecurityDashboard
from zero_trust_auth import zero_trust_auth
from config import config
from compatible_model_loader import compatible_loader

class SecuritySystem:
    def __init__(self):
        self.ids = EnhancedIntrusionDetectionSystem()
        self.blockchain = BlockchainAccessSystem()
        self.dashboard = SecurityDashboard()
        self.zero_trust = zero_trust_auth
        self.is_running = False
        self.model_loader = compatible_loader
        
    async def initialize(self):
        """Initialize all security subsystems"""
        print("🛡️ Initializing AI-Powered Security System...")
        
        try:
            # Step 1: Initialize AI Model Loader
            print("\n🔧 Step 1: Loading AI Security Models...")
            if self.model_loader.load_models():
                model_info = self.model_loader.get_model_info()
                print("✅ Enhanced IDS initialized successfully")
                print(f"📊 Model details: {model_info}")
            else:
                print("❌ AI Model loading failed")
                return False
            
            # Step 2: Initialize Zero-Trust Authentication
            print("\n🔧 Step 2: Initializing Zero-Trust Authentication...")
            zero_trust_success = await self.zero_trust.initialize()
            if not zero_trust_success:
                print("❌ Zero-Trust initialization failed")
                return False
            
            # Step 3: Initialize IDS with model loader
            ids_success = await self.ids.initialize(self.model_loader)
            if not ids_success:
                print("❌ IDS initialization failed")
                return False
                
            # Step 4: Initialize Blockchain
            blockchain_success = await self.blockchain.initialize()
            if not blockchain_success:
                print("❌ Blockchain initialization failed")
                return False
                
            # Step 5: Initialize Dashboard
            dashboard_success = await self.dashboard.initialize()
            if not dashboard_success:
                print("❌ Dashboard initialization failed")
                return False
            asyncio.create_task(self._start_dashboard_api()   )
            self.is_running = True
            print("\n🎉 Security System started successfully!")
            print("=" * 60)
            return True
            
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            return False
    async def _start_dashboard_api(self):
        """Start dashboard API server"""
        try:
            # In production, this would start the Flask server
            print("🌐 Dashboard API available at: http://localhost:8080/api")
        except Exception as e:
            print(f"Dashboard API error: {e}")       
    async def start_monitoring(self):
        """Start all monitoring services"""
        if not await self.initialize():
            print("❌ System initialization failed. Exiting...")
            return
            
        print("🚀 Starting all security monitoring services...")
        
        tasks = [
            self.ids.start_monitoring(),
            self.dashboard.start_server(),
            self._system_health_check(),
            self._zero_trust_demo_flow()  # New: Zero-Trust demo
        ]
        
        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            print(f"Monitoring error: {e}")
    
    async def _zero_trust_demo_flow(self):
        """Demonstrate Zero-Trust authentication flow"""
        print("\n👤 Starting Zero-Trust Authentication Demo...")
        
        demo_scenarios = [
            {
                'username': 'doctor_001',
                'password': 'password123_doctor_001',
                'device_id': 'device_med_001',
                'location': 'hospital_main',
                'description': 'Normal doctor access from registered device'
            },
            {
                'username': 'doctor_001', 
                'password': 'password123_doctor_001',
                'device_id': 'unknown_device',
                'location': 'coffee_shop',
                'description': 'Doctor access from unregistered device in unusual location'
            },
            {
                'username': 'admin_001',
                'password': 'wrong_password', 
                'device_id': 'device_admin_001',
                'location': 'admin_office',
                'description': 'Admin with wrong credentials'
            }
        ]
        
        scenario_index = 0
        
        while self.is_running:
            try:
                if scenario_index < len(demo_scenarios):
                    scenario = demo_scenarios[scenario_index]
                    print(f"\n🎭 Demo Scenario: {scenario['description']}")
                    
                    # Perform authentication
                    auth_result = await self.zero_trust.authenticate_user(
                        username=scenario['username'],
                        password=scenario['password'],
                        device_id=scenario['device_id'],
                        location=scenario['location']
                    )
                    
                    # Display results
                    print(f"   Authentication Result:")
                    print(f"   - Success: {auth_result['success']}")
                    print(f"   - Access Granted: {auth_result['access_granted']}")
                    print(f"   - Risk Level: {auth_result['risk_level'].value}")
                    print(f"   - Risk Score: {auth_result.get('risk_score', 0):.2f}")
                    print(f"   - Message: {auth_result['message']}")
                    
                    if auth_result['access_granted']:
                        print(f"   - Session Token: {auth_result['session_token'][:20]}...")
                    
                    scenario_index += 1
                
                await asyncio.sleep(10)  # Wait before next demo
                
            except Exception as e:
                print(f"Demo error: {e}")
                await asyncio.sleep(5)
    
    async def _system_health_check(self):
        """Continuous system health monitoring"""
        check_count = 0
        
        while self.is_running:
            try:
                # Check all subsystem status
                zero_trust_status = await self.zero_trust.get_status()
                ids_status = await self.ids.get_status()
                blockchain_status = await self.blockchain.get_status()
                dashboard_status = await self.dashboard.get_status()
                
                health_report = {
                    'timestamp': datetime.now().strftime("%H:%M:%S"),
                    'zero_trust': zero_trust_status.get('healthy', False),
                    'model': self.model_loader.is_loaded,
                    'ids': ids_status.get('healthy', False),
                    'blockchain': blockchain_status.get('healthy', False),
                    'dashboard': dashboard_status.get('healthy', False),
                    'overall': all([
                        zero_trust_status.get('healthy', False),
                        self.model_loader.is_loaded,
                        ids_status.get('healthy', False),
                        blockchain_status.get('healthy', False), 
                        dashboard_status.get('healthy', False)
                    ])
                }
                
                # Display health status periodically
                check_count += 1
                if check_count >= 3:  # Every 30 seconds
                    status_icons = {True: "✅", False: "❌"}
                    
                    print(f"\n🏥 System Health Check:")
                    print(f"   Zero-Trust Auth: {status_icons[health_report['zero_trust']]}")
                    print(f"   AI Model: {status_icons[health_report['model']]}")
                    print(f"   IDS: {status_icons[health_report['ids']]}")
                    print(f"   Blockchain: {status_icons[health_report['blockchain']]}")
                    print(f"   Dashboard: {status_icons[health_report['dashboard']]}")
                    print(f"   Overall: {status_icons[health_report['overall']]}")
                    print(f"   Timestamp: {health_report['timestamp']}")
                    print("-" * 60)
                    check_count = 0
                    
            except Exception as e:
                print(f"Health check error: {e}")
                
            await asyncio.sleep(10)
    
    async def shutdown(self):
        """Graceful shutdown"""
        print("\n🛑 Shutting down security system...")
        self.is_running = False
        
        await self.ids.shutdown()
        await self.blockchain.shutdown()
        await self.dashboard.shutdown()
        await self.zero_trust.shutdown()
        
        print("✅ Security system shut down successfully")

# Global reference for signal handling
security_system = None

def handle_signal(signum, frame):
    """Handle shutdown signals"""
    print(f"\n📡 Received signal {signum}, initiating shutdown...")
    if security_system:
        asyncio.create_task(security_system.shutdown())

async def main():
    """Main application entry point"""
    global security_system
    security_system = SecuritySystem()
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)
    
    try:
        await security_system.start_monitoring()
        
        while security_system.is_running:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n⌨️ Received keyboard interrupt")
    except Exception as e:
        print(f"\n💥 Application error: {e}")
    finally:
        if security_system:
            await security_system.shutdown()

if __name__ == "__main__":
    asyncio.run(main())