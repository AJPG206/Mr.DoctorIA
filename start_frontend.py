#!/usr/bin/env python
import subprocess
import os
import sys

# Add Node.js to PATH
os.environ['PATH'] = r'C:\Program Files\nodejs' + os.pathsep + os.environ['PATH']

# Change to frontend directory
frontend_dir = r'C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA\frontend'
os.chdir(frontend_dir)

print(f"📁 Working directory: {os.getcwd()}")
print(f"📦 Running: npm run dev")
print("=" * 60)

# Start npm run dev
try:
    process = subprocess.Popen([
        'npm',
        'run',
        'dev'
    ], 
    env=os.environ.copy()
    )
    process.wait()
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
