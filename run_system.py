# run_system.py
#!/usr/bin/env python3
"""
Main runner for the Security System
"""

import asyncio
import sys
import os

# Add src to Python path
sys.path.append('src')

from main import SecuritySystem

async def main():
    """Run the complete security system"""
    print("=" * 60)
    print("🛡️  AI-Powered Security System Starting...")
    print("=" * 60)
    
    # Check if model exists
    
    if not os.path.exists('models/ids_autoencoder_compatible.h5'):
        print("❌ LSTM model not found! Please run: python train_model.py")
        return
    
    system = SecuritySystem()
    
    try:
        await system.start_monitoring()
    except KeyboardInterrupt:
        print("\n🛑 Received shutdown signal...")
    except Exception as e:
        print(f"❌ System error: {e}")
    finally:
        await system.shutdown()

if __name__ == "__main__":
    asyncio.run(main())