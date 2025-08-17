"""
Setup script for Gemini Live API Demo

Run: python setup.py

"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    requirements = [
        "google-genai",
        "opencv-python",
        "pyaudio",
        "pillow",
        "mss",
        "asyncio",
        "websockets"
    ]

    print("Installing Gemini live dependencies")

    for package in requirements:
        try:
            print(f"Installing {package}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"{package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"Failed to install {package}")


def create_env_file():
    """Create .env file for the API key"""
    env_content = """# Gemini Live API Configuration
GEMINI_API_KEY=your_api_key_here

# Instructions:
# 1. Get your API key from: https://ai.google.dev/
# 2. Replace 'your_api_key_here' with your actual API key
# 3. Keep this file secret - don't commit to git!
"""

    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("📝 Created .env file - add your API key there!")
    else:
        print("📝 .env file already exists")

def create_gitignore():
    """Create .gitignore to protect API key"""
    gitignore_content = """.env
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.log
.vscode/
.idea/
"""
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    print("🔒 Created .gitignore to protect your API key")

if __name__ == "__main__":
    print("🤖 Gemini Live API Setup")
    print("=" * 40)
    
    install_requirements()
    create_env_file()
    create_gitignore()
    
    print("\n🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("1. Add your Gemini API key to .env file")
    print("2. Run: python gemini_live_demo.py")
    print("\n🔑 Get API key from: https://ai.google.dev/")
      

