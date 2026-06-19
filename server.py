#!/usr/bin/env python3
"""
SEO Master Pro - Python Backend Server
Run this first: python server.py
Then open: http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import urllib3
from urllib.parse import urlparse
import os

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

@app.route('/')
def index():
    """Serve the main HTML file"""
    return send_from_directory('.', 'index.html')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "server": "SEO Master Pro Backend"})

@app.route('/fetch', methods=['POST'])
def fetch_url():
    """Fetch website content and return HTML"""
    data = request.get_json()
    url = data.get('url', '')

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    # Add protocol if missing
    if not url.startswith('http://') and not url.startswith('https://'):
        url = 'https://' + url

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }

        response = requests.get(url, headers=headers, timeout=30, verify=False, allow_redirects=True)
        response.raise_for_status()

        # Ensure we got HTML
        content_type = response.headers.get('content-type', '').lower()
        if 'text/html' not in content_type and 'application/xhtml' not in content_type:
            # Try to get HTML anyway
            pass

        return jsonify({
            "html": response.text,
            "url": response.url,
            "status": response.status_code,
            "content_type": content_type
        })

    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. The website is taking too long to respond."}), 504
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Cannot connect to the website. Check the URL and try again."}), 502
    except requests.exceptions.TooManyRedirects:
        return jsonify({"error": "Too many redirects. The website may have a redirect loop."}), 508
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("  SEO Master Pro - Python Backend Server")
    print("=" * 60)
    print("  Server starting on http://localhost:5000")
    print("  Open your browser and go to: http://localhost:5000")
    print("=" * 60)
    print()
    app.run(host='0.0.0.0', port=5000, debug=False)