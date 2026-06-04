"""
AgentPulse-CLI Entry Point
"""

import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentpulse.cli import main

if __name__ == '__main__':
    main()
