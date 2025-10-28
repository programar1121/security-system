# src/blockchain.py - UPDATED WITH HYPERLEDGER INTEGRATION
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import sys
import os

# Add the root directory to Python path to import hyperledger_fabric_system
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    from hyperledger_fabric_system import HyperledgerFabricSystem, PatientRecord, AccessLog
    HYPERLEDGER_AVAILABLE = True
    print("✅ Hyperledger Fabric system available")
except ImportError as e:
    HYPERLEDGER_AVAILABLE = False
    print(f"⚠️ Hyperledger not available: {e}")
    print("🔄 Using simulation mode for blockchain")

@dataclass
class AccessRequest:
    user_id: str
    patient_id: str
    access_level: str
    timestamp: datetime

@dataclass
class MedicalRecord:
    patient_id: str
    medical_data: Dict
    access_log: List
    created_at: str

class BlockchainAccessSystem:
    def __init__(self):
        self.hyperledger_system = None
        self.simulation_data = {
            'patient_records': {},
            'access_logs': []
        }
        self.is_initialized = False
        
        if HYPERLEDGER_AVAILABLE:
            try:
                self.hyperledger_system = HyperledgerFabricSystem()
                print("🔗 Hyperledger Fabric backend initialized")
            except Exception as e:
                print(f"❌ Failed to initialize Hyperledger: {e}")
                self.hyperledger_system = None
        else:
            print("🔗 Using simulation backend for blockchain")
        
    async def initialize(self):
        """Initialize the blockchain system"""
        print("🔗 Initializing Blockchain Access System...")
        
        if self.hyperledger_system:
            try:
                success = await self.hyperledger_system.initialize()
                if success:
                    self.is_initialized = True
                    print("✅ Hyperledger Fabric System initialized")
                    return True
            except Exception as e:
                print(f"❌ Hyperledger init failed: {e}")
        
        # Fallback to simulation mode
        print("🔄 Using simulation mode for blockchain")
        await asyncio.sleep(1)
        
        # Initialize with some sample data for simulation
        self.simulation_data['patient_records'] = {
            'patient001': {
                'patient_id': 'patient001',
                'medical_data': {
                    'name': 'John Doe',
                    'age': 45,
                    'conditions': ['Hypertension'],
                    'medications': ['Lisinopril 10mg'],
                    'last_visit': datetime.now().isoformat()
                },
                'access_policies': ['doctor1', 'admin'],
                'created_at': datetime.now().isoformat()
            },
            'patient002': {
                'patient_id': 'patient002', 
                'medical_data': {
                    'name': 'Jane Smith',
                    'age': 32,
                    'conditions': ['Diabetes Type 2'],
                    'medications': ['Metformin 500mg'],
                    'last_visit': datetime.now().isoformat()
                },
                'access_policies': ['doctor2', 'admin'],
                'created_at': datetime.now().isoformat()
            }
        }
        
        self.is_initialized = True
        print("✅ Blockchain Simulation System initialized")
        return True
        
    async def request_access(self, user_id: str, patient_id: str, credentials: Dict) -> Tuple[bool, Optional[Dict]]:
        """Handle patient record access requests"""
        try:
            print(f"🔐 Access request from {user_id} for patient {patient_id}")
            
            # Step 1: Authenticate user
            if not await self._authenticate_user(user_id, credentials):
                await self._log_access(user_id, patient_id, "AUTH_FAILED")
                return False, None
                
            # Step 2: Check authorization and get record
            if self.hyperledger_system and self.is_initialized:
                # Use Hyperledger Fabric system
                return await self._handle_hyperledger_access(user_id, patient_id)
            else:
                # Use simulation system
                return await self._handle_simulation_access(user_id, patient_id)
                
        except Exception as e:
            print(f"❌ Access request error: {e}")
            await self._log_access(user_id, patient_id, f"ERROR: {str(e)}")
            return False, None
    
    async def _handle_hyperledger_access(self, user_id: str, patient_id: str) -> Tuple[bool, Optional[Dict]]:
        """Handle access using Hyperledger Fabric"""
        try:
            # Get patient record from Hyperledger
            record = await self.hyperledger_system.get_patient_record(patient_id, user_id)
            
            if record:
                # Log the access on blockchain
                await self.hyperledger_system.log_access(user_id, patient_id, "read")
                await self._log_access(user_id, patient_id, "GRANTED")
                
                # Convert to standard format
                medical_data = {
                    'patient_id': record.patient_id,
                    'encrypted_data': record.encrypted_data,
                    'access_policies': record.access_policies,
                    'created_at': record.created_at,
                    'updated_at': record.updated_at
                }
                
                return True, medical_data
            else:
                await self._log_access(user_id, patient_id, "DENIED")
                return False, None
                
        except Exception as e:
            print(f"❌ Hyperledger access error: {e}")
            await self._log_access(user_id, patient_id, "HYPERLEDGER_ERROR")
            return False, None
    
    async def _handle_simulation_access(self, user_id: str, patient_id: str) -> Tuple[bool, Optional[Dict]]:
        """Handle access using simulation mode"""
        # Check authorization
        if not await self._check_authorization(user_id, patient_id):
            await self._log_access(user_id, patient_id, "DENIED")
            return False, None
            
        # Get patient record
        record = await self._get_patient_record_simulation(patient_id)
        if record:
            await self._log_access(user_id, patient_id, "GRANTED")
            return True, record
        else:
            await self._log_access(user_id, patient_id, "RECORD_NOT_FOUND")
            return False, None
    
    async def _authenticate_user(self, user_id: str, credentials: Dict) -> bool:
        """Authenticate user with MFA simulation"""
        # Simulate MFA authentication
        await asyncio.sleep(0.1)
        
        # Check password
        if credentials.get('password') != 'secure_password':
            return False
            
        # Check MFA token (simplified)
        if credentials.get('mfa_token') != '123456':
            return False
            
        return True
    
    async def _check_authorization(self, user_id: str, patient_id: str) -> bool:
        """Check if user is authorized to access patient record"""
        # Authorization rules for simulation
        authorized_users = {
            'doctor1': ['patient001', 'patient003'],
            'doctor2': ['patient002', 'patient004'],
            'nurse1': ['patient001', 'patient002'],
            'admin': ['patient001', 'patient002', 'patient003', 'patient004']
        }
        
        return patient_id in authorized_users.get(user_id, [])
    
    async def _get_patient_record_simulation(self, patient_id: str) -> Optional[Dict]:
        """Get patient record from simulation database"""
        if patient_id in self.simulation_data['patient_records']:
            return self.simulation_data['patient_records'][patient_id]
        
        # Create a new record if it doesn't exist (for demo)
        self.simulation_data['patient_records'][patient_id] = {
            'patient_id': patient_id,
            'medical_data': {
                'name': f'Patient {patient_id}',
                'age': 35,
                'conditions': ['General Checkup'],
                'medications': [],
                'last_visit': datetime.now().isoformat()
            },
            'access_policies': ['admin'],  # Only admin by default
            'created_at': datetime.now().isoformat()
        }
        
        return self.simulation_data['patient_records'][patient_id]
    
    async def _log_access(self, user_id: str, patient_id: str, status: str):
        """Log access attempt"""
        log_entry = {
            'timestamp': datetime.now(),
            'user_id': user_id,
            'patient_id': patient_id,
            'status': status,
            'system': 'hyperledger' if self.hyperledger_system else 'simulation'
        }
        
        # Add to access logs
        self.simulation_data['access_logs'].append(log_entry)
        
        # Also log to Hyperledger if available and access was granted
        if status == "GRANTED" and self.hyperledger_system:
            try:
                await self.hyperledger_system.log_access(user_id, patient_id, "read")
            except Exception as e:
                print(f"⚠️ Failed to log to Hyperledger: {e}")
        
        print(f"📝 Access log: {user_id} -> {patient_id} = {status}")
    
    # Additional Blockchain Operations
    
    async def create_patient_record(self, patient_id: str, medical_data: Dict, creator_id: str) -> bool:
        """Create a new patient record"""
        try:
            if self.hyperledger_system:
                # Encrypt data (simplified)
                encrypted_data = f"ENCRYPTED_{json.dumps(medical_data)}"
                access_policies = [creator_id, 'admin']
                
                success = await self.hyperledger_system.create_patient_record(
                    patient_id, encrypted_data, access_policies
                )
                if success:
                    await self.hyperledger_system.log_access(creator_id, patient_id, "create")
                    return True
            else:
                # Simulation mode
                self.simulation_data['patient_records'][patient_id] = {
                    'patient_id': patient_id,
                    'medical_data': medical_data,
                    'access_policies': [creator_id, 'admin'],
                    'created_at': datetime.now().isoformat()
                }
                await self._log_access(creator_id, patient_id, "CREATED")
                return True
                
        except Exception as e:
            print(f"❌ Create record error: {e}")
            
        return False
    
    async def grant_access(self, patient_id: str, user_id: str, granter_id: str) -> bool:
        """Grant access to a patient record"""
        try:
            if self.hyperledger_system:
                return await self.hyperledger_system.grant_access(patient_id, user_id, granter_id)
            else:
                # Simulation mode
                if patient_id in self.simulation_data['patient_records']:
                    if user_id not in self.simulation_data['patient_records'][patient_id]['access_policies']:
                        self.simulation_data['patient_records'][patient_id]['access_policies'].append(user_id)
                        await self._log_access(granter_id, patient_id, f"ACCESS_GRANTED_TO_{user_id}")
                        return True
        except Exception as e:
            print(f"❌ Grant access error: {e}")
            
        return False
    
    async def get_access_history(self, patient_id: str, requester_id: str) -> List[Dict]:
        """Get access history for a patient"""
        try:
            if self.hyperledger_system and requester_id == 'admin':
                history = await self.hyperledger_system.get_access_history(patient_id)
                return [
                    {
                        'user_id': log.user_id,
                        'patient_id': log.patient_id,
                        'access_type': log.access_type,
                        'timestamp': log.timestamp,
                        'tx_id': log.tx_id
                    }
                    for log in history
                ]
            else:
                # Simulation mode or non-admin user
                return [
                    log for log in self.simulation_data['access_logs']
                    if log['patient_id'] == patient_id and 
                    (requester_id == 'admin' or log['user_id'] == requester_id)
                ]
                
        except Exception as e:
            print(f"❌ Get access history error: {e}")
            
        return []
    
    async def get_system_status(self) -> Dict:
        """Get blockchain system status"""
        if self.hyperledger_system and self.is_initialized:
            try:
                status = await self.hyperledger_system.get_system_status()
                status['backend'] = 'hyperledger_fabric'
                return status
            except Exception as e:
                print(f"❌ Hyperledger status error: {e}")
        
        # Simulation mode status
        return {
            'backend': 'simulation',
            'status': 'active',
            'patient_records_count': len(self.simulation_data['patient_records']),
            'access_logs_count': len(self.simulation_data['access_logs']),
            'initialized': self.is_initialized,
            'timestamp': datetime.now().isoformat()
        }
    
    async def shutdown(self):
        """Shutdown the blockchain system"""
        if self.hyperledger_system:
            await self.hyperledger_system.shutdown()
        
        self.is_initialized = False
        print("✅ Blockchain Access System shut down")

# Helper function for JSON serialization
import json

# Test function
async def test_blockchain_system():
    """Test the blockchain system"""
    print("🧪 Testing Blockchain System...")
    
    system = BlockchainAccessSystem()
    await system.initialize()
    
    # Test access request
    credentials = {'password': 'secure_password', 'mfa_token': '123456'}
    success, record = await system.request_access('doctor1', 'patient001', credentials)
    
    print(f"Access result: {success}")
    if success:
        print(f"Record: {record}")
    
    # Test system status
    status = await system.get_system_status()
    print(f"System status: {status}")
    
    await system.shutdown()

if __name__ == "__main__":
    asyncio.run(test_blockchain_system())