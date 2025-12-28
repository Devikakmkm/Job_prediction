"""
Quick start script for Job Market Predictor
Works on Windows CMD, PowerShell, and other terminals
"""
import subprocess
import sys
import os

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'streamlit',
        'pandas',
        'jobspy'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("📦 Installing dependencies from requirements.txt...")
        print("   This may take a few minutes...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ Dependencies installed!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing dependencies: {e}")
            print("💡 Try running manually: pip install -r requirements.txt")
            sys.exit(1)
    else:
        print("✅ All dependencies are installed!")

def create_directories():
    """Create necessary directories"""
    directories = ['data', 'models']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ Directories created!")

def check_python_version():
    """Check if Python version is 3.10+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"❌ Python 3.10+ required. Current version: {version.major}.{version.minor}")
        print("💡 Please install Python 3.10 or higher from https://www.python.org/downloads/")
        sys.exit(1)
    else:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")

def main():
    print("=" * 60)
    print("🚀 Job Market Predictor - Quick Start")
    print("=" * 60)
    
    print("\n📋 Checking Python version...")
    check_python_version()
    
    print("\n📋 Checking dependencies...")
    check_dependencies()
    
    print("\n📁 Creating directories...")
    create_directories()
    
    print("\n" + "=" * 60)
    print("🌐 Starting Streamlit app...")
    print("=" * 60)
    print("\n👉 The app will open in your browser at http://localhost:8501")
    print("👉 Press Ctrl+C to stop the server\n")
    print("-" * 60 + "\n")
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("👋 App stopped. Goodbye!")
        print("=" * 60)
    except FileNotFoundError:
        print("\n❌ Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
        print("✅ Streamlit installed. Please run this script again.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Try running manually:")
        print("   streamlit run app.py")

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()

