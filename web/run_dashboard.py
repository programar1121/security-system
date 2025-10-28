# run_dashboard.py
#!/usr/bin/env python3
"""
Quick dashboard runner
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import flask
        import flask_socketio
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Installing required packages...")
        
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "flask-socketio", "python-socketio", "plotly", "pandas"])
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False

def main():
    print("🛡️ Starting AI Security Dashboard...")
    
    if not check_dependencies():
        print("❌ Cannot start dashboard due to missing dependencies")
        return
    
    # Check if web_dashboard.py exists
    if not os.path.exists('web_dashboard.py'):
        print("❌ web_dashboard.py not found in current directory")
        print("Please make sure you're running this from your security_system root directory")
        return
    
    print("📊 Starting web server...")
    print("🌐 Dashboard will be available at: http://localhost:5000")
    print("⚡ Press Ctrl+C to stop the dashboard")
    
    try:
        # Import and run the dashboard
        from web_dashboard import app, updater
        
        # Start background updates
        updater.start()
        
        # Run the app
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")

if __name__ == '__main__':
    main()