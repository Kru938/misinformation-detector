#!/usr/bin/env python3
"""
Simple demo server for the misinformation detector UI.
This version works without complex dependencies for demonstration.
"""

import json
import time
import uuid
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import os
from pathlib import Path


class DemoMisinformationAPI(SimpleHTTPRequestHandler):
    """Demo API handler that serves static files and provides mock API endpoints."""
    
    def __init__(self, *args, **kwargs):
        # Set the directory to serve static files from
        self.directory = str(Path(__file__).parent / "static")
        super().__init__(*args, directory=self.directory, **kwargs)
    
    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/':
            # Serve the main HTML file
            self.serve_file('index.html')
        elif parsed_path.path == '/health':
            self.send_json_response({
                "status": "healthy",
                "service": "misinformation-detector-demo",
                "version": "0.1.0"
            })
        elif parsed_path.path == '/api/v1/stats':
            self.send_json_response({
                "total_detections": 42,
                "suspicious_count": 15,
                "credible_count": 27,
                "avg_confidence_score": 0.73,
                "system_status": "operational",
                "last_updated": datetime.utcnow().isoformat() + "Z"
            })
        elif parsed_path.path.startswith('/api/v1/educational-content'):
            query_params = parse_qs(parsed_path.query)
            topic = query_params.get('topic', ['general'])[0]
            self.send_educational_content(topic)
        else:
            # Serve static files
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests."""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/v1/detect':
            self.handle_detection_request()
        elif parsed_path.path == '/api/v1/feedback':
            self.handle_feedback_request()
        else:
            self.send_error(404, "Endpoint not found")
    
    def handle_detection_request(self):
        """Handle misinformation detection requests."""
        try:
            # Read request body
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            request_data = json.loads(post_data.decode('utf-8'))
            
            # Simulate processing time
            time.sleep(1.5)
            
            # Simple demo analysis
            content = request_data.get('content', '')
            content_lower = content.lower()
            
            # Demo keyword analysis
            suspicious_keywords = ['breaking', 'shocking', 'unbelievable', 'secret', 'exposed', 'must read']
            emotional_keywords = ['amazing', 'incredible', 'outrageous', 'disgusting', 'terrifying']
            credible_keywords = ['study shows', 'research indicates', 'according to experts', 'peer reviewed']
            
            suspicious_count = sum(1 for keyword in suspicious_keywords if keyword in content_lower)
            emotional_count = sum(1 for keyword in emotional_keywords if keyword in content_lower)
            credible_count = sum(1 for keyword in credible_keywords if keyword in content_lower)
            
            # Calculate confidence score
            suspicion_score = min((suspicious_count * 0.3 + emotional_count * 0.2) / max(len(content.split()) / 50, 1), 1.0)
            
            # Determine risk level
            if suspicion_score < 0.3:
                risk_level = "low"
            elif suspicion_score < 0.7:
                risk_level = "medium"
            else:
                risk_level = "high"
            
            # Generate flags
            flags = []
            if emotional_count > 0:
                flags.append({"type": "Emotional Language", "description": "Content uses emotional language that may bias judgment"})
            if suspicious_count > 0:
                flags.append({"type": "Suspicious Patterns", "description": "Content shows patterns associated with misinformation"})
            if credible_count == 0 and suspicious_count > 0:
                flags.append({"type": "Unverified Claims", "description": "Claims lack credible source references"})
            
            # Generate response
            response = {
                "is_suspicious": suspicion_score > 0.5,
                "confidence_score": min(suspicion_score + 0.2, 1.0),
                "risk_level": risk_level,
                "detection_id": f"demo_{uuid.uuid4().hex[:8]}",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "flags": flags,
                "analysis": {"summary": f"Analyzed {len(content)} characters of text content"},
                "educational_content": {
                    "insights": [{
                        "title": "Media Literacy Tip",
                        "description": "Always verify information from multiple credible sources before sharing. Look for author credentials, publication date, and potential bias in the content."
                    }]
                },
                "recommendations": [
                    "Verify this information with multiple reliable sources",
                    "Look for corroborating evidence from established news outlets",
                    "Check fact-checking websites for related claims",
                    "Consider the source's reputation and potential bias"
                ]
            }
            
            self.send_json_response(response)
            
        except Exception as e:
            self.send_error(500, f"Detection failed: {str(e)}")
    
    def handle_feedback_request(self):
        """Handle user feedback."""
        try:
            # Read request body
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            feedback_data = json.loads(post_data.decode('utf-8'))
            
            # Just acknowledge the feedback
            response = {
                "message": "Feedback submitted successfully",
                "detection_id": feedback_data.get("detection_id", "unknown")
            }
            
            self.send_json_response(response)
            
        except Exception as e:
            self.send_error(500, f"Feedback submission failed: {str(e)}")
    
    def send_educational_content(self, topic):
        """Send educational content based on topic."""
        content_map = {
            "sources": {
                "topic": "sources",
                "level": "beginner",
                "content": {
                    "title": "Source Verification",
                    "description": "Learn how to evaluate the credibility of information sources and authors.",
                    "key_points": [
                        "Check the author's credentials and expertise",
                        "Look for publication information and contact details",
                        "Verify the website's domain and reputation",
                        "Check for editorial standards and fact-checking processes",
                        "Look for citations and references to original sources"
                    ],
                    "resources": [{
                        "title": "Fact-checking websites",
                        "links": [
                            "https://www.factcheck.org",
                            "https://www.snopes.com",
                            "https://www.politifact.com"
                        ]
                    }]
                }
            },
            "thinking": {
                "topic": "thinking",
                "level": "beginner",
                "content": {
                    "title": "Critical Thinking",
                    "description": "Develop analytical skills to evaluate claims and identify logical fallacies.",
                    "key_points": [
                        "Question extraordinary claims that lack evidence",
                        "Look for logical fallacies and emotional manipulation",
                        "Consider alternative explanations and perspectives",
                        "Distinguish between correlation and causation",
                        "Evaluate the quality and relevance of evidence"
                    ],
                    "resources": [{
                        "title": "Critical thinking resources",
                        "links": [
                            "https://www.criticalthinking.org",
                            "https://yourlogicalfallacyis.com"
                        ]
                    }]
                }
            }
        }
        
        content = content_map.get(topic, content_map["sources"])
        self.send_json_response(content)
    
    def serve_file(self, filename):
        """Serve a specific file."""
        filepath = Path(self.directory) / filename
        if filepath.exists():
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            with open(filepath, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, f"File not found: {filename}")
    
    def send_json_response(self, data, status_code=200):
        """Send JSON response."""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()


def main():
    """Start the demo server."""
    port = 8000
    
    # Check if static directory exists
    static_dir = Path(__file__).parent / "static"
    if not static_dir.exists():
        print("❌ Static directory not found. Please make sure the frontend files are in the 'static' directory.")
        return
    
    # Check if index.html exists
    index_file = static_dir / "index.html"
    if not index_file.exists():
        print("❌ index.html not found in static directory.")
        return
    
    print(f"🚀 Starting Misinformation Detector Demo Server...")
    print(f"📂 Serving files from: {static_dir}")
    print(f"🌐 Server running at: http://localhost:{port}")
    print(f"💡 This is a demo version with mock AI analysis")
    print(f"⏹️  Press Ctrl+C to stop the server")
    
    try:
        # Listen on all interfaces (0.0.0.0) so mobile devices can connect
        server = HTTPServer(('0.0.0.0', port), DemoMisinformationAPI)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")


if __name__ == '__main__':
    main()