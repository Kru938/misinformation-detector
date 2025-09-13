#!/usr/bin/env python3
"""
Basic test to verify our misinformation detector setup.
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from detector.core import MisinformationDetector, DetectionRequest
    print("✓ Successfully imported detector modules")
    
    # Test basic functionality
    detector = MisinformationDetector()
    print("✓ Successfully created detector instance")
    
    # Test detection request
    request = DetectionRequest(
        content="This is a test article about breaking news that sounds suspicious",
        content_type="text"
    )
    print("✓ Successfully created detection request")
    
    print("\nBasic setup verification completed!")
    print("The misinformation detector is ready to use.")
    
    print("\nTo run the full application:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the server: python -m src.main")
    print("3. Open browser to: http://localhost:8000")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)