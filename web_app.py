"""
Web application for displaying trading pattern analysis results
Flask-based interface showing real-time analysis data
"""

import logging
import threading
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, jsonify, send_file

logger = logging.getLogger(__name__)

class WebApp:
    def __init__(self):
        self.app = Flask(__name__)
        self.app.secret_key = 'trading-analysis-secret-key'
        self.results = []
        self.setup_routes()
    
    def setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            """Main dashboard page"""
            return render_template('index.html')
        
        @self.app.route('/api/results')
        def get_results():
            """API endpoint for latest analysis results"""
            return jsonify({
                'success': True,
                'results': self.results,
                'total_count': len(self.results)
            })
        
        @self.app.route('/api/latest')
        def get_latest():
            """API endpoint for the most recent analysis"""
            if self.results:
                return jsonify({
                    'success': True,
                    'result': self.results[-1]
                })
            return jsonify({
                'success': False,
                'message': 'No analysis results available'
            })
        
        @self.app.route('/screenshot/<path:filename>')
        def get_screenshot(filename):
            """Serve screenshot files"""
            try:
                screenshot_path = Path('screenshots') / filename
                if screenshot_path.exists():
                    return send_file(screenshot_path)
                else:
                    return "Screenshot not found", 404
            except Exception as e:
                logger.error(f"Error serving screenshot: {e}")
                return "Error serving screenshot", 500
        
        @self.app.route('/api/stats')
        def get_stats():
            """API endpoint for analysis statistics"""
            if not self.results:
                return jsonify({
                    'success': True,
                    'stats': {
                        'total_analyses': 0,
                        'patterns_detected': 0,
                        'bullish_patterns': 0,
                        'bearish_patterns': 0,
                        'high_confidence_trades': 0
                    }
                })
            
            stats = {
                'total_analyses': len(self.results),
                'patterns_detected': len([r for r in self.results if r.get('pattern_detected')]),
                'bullish_patterns': len([r for r in self.results if r.get('pattern_type') == 'bullish_engulfing']),
                'bearish_patterns': len([r for r in self.results if r.get('pattern_type') == 'bearish_engulfing']),
                'high_confidence_trades': len([r for r in self.results if r.get('trade_viability') == 'high'])
            }
            
            return jsonify({
                'success': True,
                'stats': stats
            })
    
    def update_results(self, new_results):
        """Update analysis results"""
        self.results = new_results.copy()
        logger.debug(f"Updated web app with {len(self.results)} results")
    
    def run(self):
        """Run Flask web application"""
        try:
            logger.info("Starting web application on port 5000")
            self.app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        except Exception as e:
            logger.error(f"Error running web application: {e}")
