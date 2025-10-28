# setup_hyperledger.py - UPDATED
import os
import subprocess
import sys

def check_prerequisites():
    """Check if required tools are installed"""
    prerequisites = {
        'docker': 'docker --version',
        'docker-compose': 'docker-compose --version',
        'node': 'node --version',
        'python': 'python --version'
    }
    
    print("🔍 Checking prerequisites...")
    all_ok = True
    
    for tool, command in prerequisites.items():
        try:
            result = subprocess.run(command.split(), capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {tool}: {result.stdout.strip()}")
            else:
                print(f"❌ {tool}: Not installed")
                all_ok = False
        except:
            print(f"❌ {tool}: Not installed")
            all_ok = False
    
    # Check npm separately since it might come with Node.js
    try:
        npm_result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        if npm_result.returncode == 0:
            print(f"✅ npm: {npm_result.stdout.strip()}")
        else:
            print(f"⚠️ npm: Not found (but we can proceed with simulation)")
            # Don't fail for npm since we have simulation mode
    except:
        print(f"⚠️ npm: Not found (but we can proceed with simulation)")
    
    return all_ok

def create_network_structure():
    """Create Hyperledger Fabric network structure"""
    print("📁 Creating Hyperledger network structure...")
    
    directories = [
        'hyperledger/network',
        'hyperledger/chaincode',
        'hyperledger/application',
        'hyperledger/crypto-config',
        'hyperledger/channel-artifacts'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created: {directory}")
    
    # Create chaincode directory with sample
    chaincode_path = 'hyperledger/chaincode/patient-records.js'
    if not os.path.exists(chaincode_path):
        with open(chaincode_path, 'w') as f:
            f.write("""// Patient Records Chaincode - Placeholder
console.log('Patient Records chaincode ready');
""")
        print(f"✅ Created: {chaincode_path}")
    
    print("✅ Network structure created")

def install_additional_dependencies():
    """Install additional Python dependencies for Hyperledger"""
    print("📦 Installing additional dependencies...")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'aiohttp'], check=True)
        print("✅ aiohttp installed")
    except:
        print("⚠️ Could not install aiohttp, but simulation will work")

def main():
    print("=" * 60)
    print("🏥 Hyperledger Fabric Setup for Medical Security System")
    print("=" * 60)
    
    if not check_prerequisites():
        print("\n⚠️ Some prerequisites missing, but we can use simulation mode")
        print("Required for full setup: Docker, Docker Compose, Node.js")
        print("Simulation mode will work without these")
    
    create_network_structure()
    install_additional_dependencies()
    
    print("\n🎉 Setup completed!")
    print("🔧 You can now run the Hyperledger implementation in simulation mode")
    print("👉 Run: python hyperledger_fabric_system.py")

if __name__ == "__main__":
    main()