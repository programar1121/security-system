# diagnose_dashboard.py
import asyncio
import sys
import os

sys.path.append('src')

async def diagnose_security_system():
    print("🔍 Diagnosing Security System Connection...")
    
    try:
        from main import SecuritySystem
        from ids_system import EnhancedIntrusionDetectionSystem
        from blockchain import BlockchainAccessSystem
        
        print("✅ All imports successful")
        
        # Initialize security system
        security_system = SecuritySystem()
        await security_system.initialize()
        print("✅ Security system initialized")
        
        # Check IDS status
        if hasattr(security_system, 'ids'):
            ids_status = await security_system.ids.get_status()
            print(f"📊 IDS Status: {ids_status}")
            print(f"   - Total packets: {ids_status.get('total_packets', 0)}")
            print(f"   - Anomalies detected: {ids_status.get('anomalies_detected', 0)}")
            print(f"   - Is monitoring: {ids_status.get('healthy', False)}")
            
            # Check if detection history exists
            if hasattr(security_system.ids, 'detection_history'):
                print(f"   - Detection history: {len(security_system.ids.detection_history)} alerts")
            else:
                print("   - ❌ No detection history found")
                
        # Check Blockchain status
        if hasattr(security_system, 'blockchain'):
            blockchain_status = await security_system.blockchain.get_system_status()
            print(f"🔗 Blockchain Status: {blockchain_status}")
            
        # Check if monitoring is active
        if hasattr(security_system.ids, 'is_monitoring'):
            print(f"🔍 IDS Monitoring Active: {security_system.ids.is_monitoring}")
        else:
            print("🔍 ❌ IDS Monitoring status unknown")
            
        return security_system
        
    except Exception as e:
        print(f"❌ Diagnosis failed: {e}")
        import traceback
        traceback.print_exc()
        return None

async def start_real_monitoring():
    """Start the security system with real monitoring"""
    print("\n🚀 Starting Real Monitoring...")
    
    try:
        from main import SecuritySystem
        
        security_system = SecuritySystem()
        await security_system.initialize()
        
        # Start actual monitoring
        await security_system.start_monitoring()
        print("✅ Real monitoring started!")
        
        # Check status after starting
        await asyncio.sleep(2)  # Give it time to start
        
        ids_status = await security_system.ids.get_status()
        print(f"📊 After start - Packets: {ids_status.get('total_packets', 0)}")
        
        return security_system
        
    except Exception as e:
        print(f"❌ Failed to start monitoring: {e}")
        return None

if __name__ == '__main__':
    print("=" * 60)
    print("🛡️  Security System Diagnostic")
    print("=" * 60)
    
    # Run diagnosis
    security_system = asyncio.run(diagnose_security_system())
    
    if security_system:
        print("\n" + "=" * 40)
        print("💡 To get REAL data, you need to:")
        print("   1. Start monitoring with: await security_system.start_monitoring()")
        print("   2. Wait for packets to be processed")
        print("   3. Check that detection_history has actual alerts")
        print("=" * 40)
        
        # Ask if user wants to start real monitoring
        response = input("\nStart real monitoring now? (y/n): ")
        if response.lower() == 'y':
            asyncio.run(start_real_monitoring())
    else:
        print("\n❌ Cannot connect to security system")