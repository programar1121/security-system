# hyperledger_fabric_system.py - UPDATED WITH BUG FIXES
import asyncio
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import os

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    print("⚠️ aiohttp not available, using simulation mode only")

@dataclass
class PatientRecord:
    patient_id: str
    encrypted_data: str
    access_policies: List[str]
    created_at: str
    updated_at: str

@dataclass
class AccessLog:
    log_id: str
    user_id: str
    patient_id: str
    access_type: str
    timestamp: str
    tx_id: str
    block_number: int

class HyperledgerFabricSystem:
    def __init__(self):
        self.network_config = {
            'api_url': 'http://localhost:3000/api',
            'channel_name': 'medical-channel',
            'chaincode_name': 'patient-records',
            'msp_id': 'HospitalMSP',
            'user_id': 'admin'
        }
        self.is_connected = False
        self.session = None
        self.simulation_data = {
            'patient_records': {},
            'access_logs': []
        }
        
    async def initialize(self):
        """Initialize connection to Hyperledger Fabric network"""
        print("🔗 Initializing Hyperledger Fabric Connection...")
        
        if not AIOHTTP_AVAILABLE:
            print("⚠️ aiohttp not available, using simulation mode")
            return await self._start_fallback_mode()
            
        try:
            self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5))
            
            # Test connection to Fabric API
            async with self.session.get(f"{self.network_config['api_url']}/health") as response:
                if response.status == 200:
                    self.is_connected = True
                    print("✅ Connected to Hyperledger Fabric Network")
                    return True
                else:
                    print("❌ Cannot connect to Hyperledger API")
                    return await self._start_fallback_mode()
                    
        except Exception as e:
            print(f"❌ Hyperledger connection failed: {e}")
            return await self._start_fallback_mode()
    
    async def _start_fallback_mode(self):
        """Start fallback mode with local simulation"""
        print("🔄 Starting Hyperledger Fallback Mode (Simulation)")
        self.is_connected = False
        
        # Initialize with some sample data
        self.simulation_data['patient_records']['patient001'] = {
            'patient_id': 'patient001',
            'encrypted_data': 'ENCRYPTED_MEDICAL_DATA_001',
            'access_policies': ['doctor1', 'admin'],
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        return True
    
    async def invoke_chaincode(self, function_name: str, args: List[str]) -> Dict:
        """Invoke chaincode function"""
        if not self.is_connected:
            return await self._simulate_chaincode(function_name, args)
            
        try:
            payload = {
                'fcn': function_name,
                'args': args,
                'channel': self.network_config['channel_name'],
                'chaincode': self.network_config['chaincode_name']
            }
            
            async with self.session.post(
                f"{self.network_config['api_url']}/invoke",
                json=payload
            ) as response:
                result = await response.json()
                return result
                
        except Exception as e:
            print(f"❌ Chaincode invoke failed: {e}")
            return await self._simulate_chaincode(function_name, args)
    
    async def query_chaincode(self, function_name: str, args: List[str]) -> Dict:
        """Query chaincode function"""
        if not self.is_connected:
            return await self._simulate_query(function_name, args)
            
        try:
            payload = {
                'fcn': function_name,
                'args': args,
                'channel': self.network_config['channel_name'],
                'chaincode': self.network_config['chaincode_name']
            }
            
            async with self.session.post(
                f"{self.network_config['api_url']}/query",
                json=payload
            ) as response:
                result = await response.json()
                return result
                
        except Exception as e:
            print(f"❌ Chaincode query failed: {e}")
            return await self._simulate_query(function_name, args)
    
    async def _simulate_chaincode(self, function_name: str, args: List[str]) -> Dict:
        """Simulate chaincode invocation for development"""
        print(f"🔧 Simulating chaincode: {function_name} with args {args}")
        
        # Simulate blockchain transaction
        await asyncio.sleep(0.3)
        
        tx_id = f"tx_{hashlib.sha256(str(datetime.now()).encode()).hexdigest()[:16]}"
        
        # Handle different chaincode functions
        if function_name == 'CreatePatientRecord':
            patient_id, encrypted_data, access_policies_json = args
            access_policies = json.loads(access_policies_json)
            
            self.simulation_data['patient_records'][patient_id] = {
                'patient_id': patient_id,
                'encrypted_data': encrypted_data,
                'access_policies': access_policies,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
        elif function_name == 'GrantAccess':
            patient_id, user_id, granter_id = args
            if patient_id in self.simulation_data['patient_records']:
                if user_id not in self.simulation_data['patient_records'][patient_id]['access_policies']:
                    self.simulation_data['patient_records'][patient_id]['access_policies'].append(user_id)
                    self.simulation_data['patient_records'][patient_id]['updated_at'] = datetime.now().isoformat()
        
        elif function_name == 'LogAccess':
            user_id, patient_id, access_type, timestamp = args
            log_id = f"log_{len(self.simulation_data['access_logs']) + 1}"
            
            access_log = {
                'log_id': log_id,
                'user_id': user_id,
                'patient_id': patient_id,
                'access_type': access_type,
                'timestamp': timestamp,
                'tx_id': tx_id,
                'block_number': len(self.simulation_data['access_logs']) + 1
            }
            
            self.simulation_data['access_logs'].append(access_log)
        
        return {
            'success': True,
            'message': f'Simulated {function_name}',
            'transactionId': tx_id,
            'payload': f'Simulated response for {function_name}'
        }
    
    async def _simulate_query(self, function_name: str, args: List[str]) -> Dict:
        """Simulate chaincode query for development"""
        print(f"🔧 Simulating query: {function_name} with args {args}")
        
        await asyncio.sleep(0.2)
        
        # Mock data for different query functions
        if function_name == 'GetPatientRecord':
            patient_id, user_id = args
            
            if patient_id in self.simulation_data['patient_records']:
                record = self.simulation_data['patient_records'][patient_id]
                
                # Check access control
                if user_id not in record['access_policies'] and user_id != 'admin':
                    return {'success': False, 'error': 'Access denied'}
                
                # Log the access
                await self._simulate_chaincode('LogAccess', [
                    user_id, patient_id, 'read', datetime.now().isoformat()
                ])
                
                return {
                    'success': True,
                    'result': json.dumps(record)
                }
            else:
                return {'success': False, 'error': 'Patient record not found'}
                
        elif function_name == 'GetAccessHistory':
            patient_id = args[0]
            
            # Filter logs for this patient
            patient_logs = [
                log for log in self.simulation_data['access_logs'] 
                if log['patient_id'] == patient_id
            ]
            
            return {
                'success': True,
                'result': json.dumps(patient_logs)
            }
        
        return {'success': True, 'result': 'Simulated query result'}

    # Medical Records Management
    async def create_patient_record(self, patient_id: str, encrypted_data: str, access_policies: List[str]) -> bool:
        """Create a new patient record on the blockchain"""
        result = await self.invoke_chaincode('CreatePatientRecord', [
            patient_id, encrypted_data, json.dumps(access_policies)
        ])
        return result.get('success', False)
    
    async def get_patient_record(self, patient_id: str, user_id: str) -> Optional[PatientRecord]:
        """Get patient record from blockchain with access control"""
        result = await self.query_chaincode('GetPatientRecord', [patient_id, user_id])
        
        if result.get('success') and result.get('result'):
            data = json.loads(result['result'])
            return PatientRecord(
                patient_id=data['patient_id'],
                encrypted_data=data['encrypted_data'],
                access_policies=data['access_policies'],
                created_at=data['created_at'],
                updated_at=data['updated_at']
            )
        return None
    
    async def update_patient_record(self, patient_id: str, encrypted_data: str, user_id: str) -> bool:
        """Update patient record on blockchain"""
        result = await self.invoke_chaincode('UpdatePatientRecord', [
            patient_id, encrypted_data, user_id
        ])
        return result.get('success', False)
    
    # Access Control
    async def grant_access(self, patient_id: str, user_id: str, granter_id: str) -> bool:
        """Grant access to patient record"""
        result = await self.invoke_chaincode('GrantAccess', [
            patient_id, user_id, granter_id
        ])
        return result.get('success', False)
    
    async def revoke_access(self, patient_id: str, user_id: str, revoker_id: str) -> bool:
        """Revoke access from patient record"""
        result = await self.invoke_chaincode('RevokeAccess', [
            patient_id, user_id, revoker_id
        ])
        return result.get('success', False)
    
    # Audit and Compliance
    async def log_access(self, user_id: str, patient_id: str, access_type: str) -> bool:
        """Log access attempt on blockchain"""
        result = await self.invoke_chaincode('LogAccess', [
            user_id, patient_id, access_type, datetime.now().isoformat()
        ])
        return result.get('success', False)
    
    async def get_access_history(self, patient_id: str) -> List[AccessLog]:
        """Get complete access history for a patient"""
        result = await self.query_chaincode('GetAccessHistory', [patient_id])
        
        if result.get('success') and result.get('result'):
            try:
                history_data = json.loads(result['result'])
                return [
                    AccessLog(
                        log_id=log.get('log_id', f"log_{i}"),
                        user_id=log['user_id'],
                        patient_id=log['patient_id'],
                        access_type=log['access_type'],
                        timestamp=log['timestamp'],
                        tx_id=log.get('tx_id', 'simulated_tx'),
                        block_number=log.get('block_number', i)
                    )
                    for i, log in enumerate(history_data)
                ]
            except Exception as e:
                print(f"Error parsing access history: {e}")
                return []
        return []
    
    async def verify_record_integrity(self, patient_id: str) -> Dict:
        """Verify that patient record hasn't been tampered with"""
        result = await self.query_chaincode('VerifyRecordIntegrity', [patient_id])
        return result
    
    # System Management
    async def get_system_status(self) -> Dict:
        """Get Hyperledger system status"""
        if self.is_connected:
            try:
                async with self.session.get(f"{self.network_config['api_url']}/status") as response:
                    return await response.json()
            except:
                pass
        
        return {
            'status': 'simulation_mode',
            'blocks_processed': len(self.simulation_data['access_logs']),
            'transactions_count': len(self.simulation_data['access_logs']) + len(self.simulation_data['patient_records']),
            'channel_name': self.network_config['channel_name'],
            'chaincode_version': '1.0',
            'timestamp': datetime.now().isoformat(),
            'patient_records_count': len(self.simulation_data['patient_records']),
            'access_logs_count': len(self.simulation_data['access_logs'])
        }
    
    async def shutdown(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
        print("✅ Hyperledger Fabric System shut down")

# Example usage and testing
async def demo_hyperledger_system():
    """Demonstrate the Hyperledger Fabric system"""
    print("=" * 60)
    print("🏥 Hyperledger Fabric Medical Records System")
    print("=" * 60)
    
    fabric_system = HyperledgerFabricSystem()
    
    try:
        # Initialize system
        await fabric_system.initialize()
        
        # Create sample patient records
        print("\n📝 Creating patient records...")
        success = await fabric_system.create_patient_record(
            patient_id="patient001",
            encrypted_data="ENCRYPTED_MEDICAL_DATA_001",
            access_policies=["doctor1", "admin"]
        )
        print(f"✅ Patient record created: {success}")
        
        # Grant access to another doctor
        print("\n🔐 Granting access...")
        success = await fabric_system.grant_access(
            patient_id="patient001",
            user_id="doctor2",
            granter_id="admin"
        )
        print(f"✅ Access granted: {success}")
        
        # Access patient record
        print("\n👨‍⚕️ Accessing patient record...")
        record = await fabric_system.get_patient_record("patient001", "doctor1")
        if record:
            print(f"✅ Record retrieved for: {record.patient_id}")
            print(f"   Access policies: {record.access_policies}")
        
        # Log access
        print("\n📊 Logging access...")
        await fabric_system.log_access("doctor1", "patient001", "read")
        
        # Get access history
        print("\n🕐 Retrieving access history...")
        history = await fabric_system.get_access_history("patient001")
        print(f"✅ Found {len(history)} access records")
        for log in history:
            print(f"   - {log.user_id} accessed at {log.timestamp}")
        
        # Verify integrity
        print("\n🔍 Verifying record integrity...")
        integrity = await fabric_system.verify_record_integrity("patient001")
        print(f"✅ Integrity check: {integrity.get('success', False)}")
        
        # System status
        print("\n📈 System Status:")
        status = await fabric_system.get_system_status()
        for key, value in status.items():
            print(f"   {key}: {value}")
            
    except Exception as e:
        print(f"❌ Demo error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await fabric_system.shutdown()

if __name__ == "__main__":
    asyncio.run(demo_hyperledger_system())