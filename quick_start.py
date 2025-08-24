#!/usr/bin/env python3
"""
Quick Start Script for Flight Scheduling Analysis System
Helps users get the system running quickly with sample data and setup
"""

import os
import sys
import subprocess
import time

def print_banner():
    """Print welcome banner"""
    print("=" * 70)
    print("✈️  FLIGHT SCHEDULING ANALYSIS SYSTEM - QUICK START")
    print("=" * 70)
    print("AI-powered flight scheduling optimization for busy airports")
    print("=" * 70)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def generate_sample_data():
    """Generate sample flight data"""
    print("\n🛫 Generating sample flight data...")
    try:
        from sample_data import generate_sample_flight_data
        df = generate_sample_flight_data()
        print(f"✅ Sample data generated: {len(df):,} flights")
        return True
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating project directories...")
    directories = ['models', 'uploads', 'reports']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}/")
    
    return True

def check_system_health():
    """Check if the system is ready to run"""
    print("\n🔍 Checking system health...")
    
    # Check if main files exist
    required_files = ['main.py', 'requirements.txt', 'backend/__init__.py']
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing required files: {', '.join(missing_files)}")
        return False
    
    # Check if sample data exists
    if not os.path.exists("sample_flight_data.xlsx"):
        print("⚠️  Sample data not found, will generate during startup")
    
    print("✅ System health check passed")
    return True

def start_application():
    """Start the Flight Scheduling Analysis System"""
    print("\n🚀 Starting Flight Scheduling Analysis System...")
    print("This will start the web application and dashboard.")
    print("Press Ctrl+C to stop the application.")
    
    try:
        # Start the main application
        subprocess.run([sys.executable, "main.py"])
    except KeyboardInterrupt:
        print("\n\n🛑 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")

def show_next_steps():
    """Show next steps for users"""
    print("\n" + "=" * 70)
    print("🎯 NEXT STEPS")
    print("=" * 70)
    print("1. 📊 Dashboard: http://localhost:8000/dashboard/")
    print("2. 🔌 API Documentation: http://localhost:8000/docs")
    print("3. 📈 Health Check: http://localhost:8000/health")
    print("4. 📁 Sample Data: sample_flight_data.xlsx")
    print("5. 📚 Documentation: README.md and PROJECT_OUTLINE.md")
    print("\n💡 TIP: Use the NLP query interface to ask questions like:")
    print("   - 'What are the busiest hours?'")
    print("   - 'Which runway performs best?'")
    print("   - 'How can I optimize flight schedules?'")
    print("=" * 70)

def main():
    """Main quick start function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Please upgrade Python and try again")
        return
    
    # Create directories
    if not create_directories():
        print("\n❌ Failed to create directories")
        return
    
    # Check system health
    if not check_system_health():
        print("\n❌ System health check failed")
        return
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Failed to install requirements")
        print("Please run: pip install -r requirements.txt")
        return
    
    # Generate sample data if needed
    if not os.path.exists("sample_flight_data.xlsx"):
        if not generate_sample_data():
            print("\n❌ Failed to generate sample data")
            print("The system will generate data during startup")
    
    # Show next steps
    show_next_steps()
    
    # Ask if user wants to start the application
    print("\n🤔 Would you like to start the application now? (y/n): ", end="")
    response = input().lower().strip()
    
    if response in ['y', 'yes', '']:
        start_application()
    else:
        print("\n📋 To start the application later, run:")
        print("   python main.py")
        print("\n🎉 Setup complete! You're ready to use the Flight Scheduling Analysis System.")

if __name__ == "__main__":
    main()
