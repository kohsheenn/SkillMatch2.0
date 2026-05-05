#!/usr/bin/env python3
"""
SkillMatch Local Server
Run this to start the chatbot at http://localhost:8000
"""
import http.server
import socketserver
import webbrowser
import os
import sys

PORT = 8000

# Make sure we're in the right directory
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Check skill_db.json exists
if not os.path.exists('skill_db.json'):
    print("ERROR: skill_db.json not found in this folder!")
    print("Make sure skill_db.json is in the same folder as this script.")
    sys.exit(1)

print("=" * 50)
print("  SkillMatch Assistant")
print("=" * 50)
print(f"  Starting server on http://localhost:{PORT}")
print(f"  Opening browser automatically...")
print(f"  Press Ctrl+C to stop")
print("=" * 50)

Handler = http.server.SimpleHTTPRequestHandler
Handler.log_message = lambda *args: None  # Suppress logs

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    webbrowser.open(f"http://localhost:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server stopped.")
