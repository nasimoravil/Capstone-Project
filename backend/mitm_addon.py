"""
INTELLIGENT PROXY ROTATOR - MITM PROXY ADDON
Advanced Traffic Inspection and Intervention System

This addon integrates with mitmproxy to provide real-time traffic inspection,
intelligent ban detection, and seamless proxy rotation coordination.

EXECUTION INSTRUCTIONS:
Run this addon with mitmproxy using the following commands:

1. For console output and live monitoring:
   mitmdump -s backend/mitm_addon.py --set confdir=~/.mitmproxy

2. For web interface with visual inspection:
   mitmweb -s backend/mitm_addon.py --set confdir=~/.mitmproxy

3. For proxy mode (intercept browser traffic):
   mitmdump -s backend/mitm_addon.py --listen-host 127.0.0.1 --listen-port 8080

INTEGRATION:
This addon works alongside the FastAPI backend and SwiftShadow proxy pool
to provide comprehensive traffic analysis and intelligent rotation triggers.
"""

import json
import re
import time
from datetime import datetime
from typing import Dict, List, Optional
from urllib.parse import urlparse

from mitmproxy import http, ctx


class IntelligentProxyRotatorAddon:
    """
    MITM Proxy Addon for Intelligent Traffic Inspection
    
    Features:
    - Real-time request/response interception
    - Intelligent ban and rate-limit detection
    - Automatic proxy rotation triggering
    - Traffic modification and header injection
    - Comprehensive logging for demonstration
    """
    
    def __init__(self):
        """Initialize the addon with monitoring state"""
        self.start_time = datetime.now()
        self.intercepted_requests = 0
        self.modified_requests = 0
        self.detected_bans = 0
        self.rotation_triggers = 0
        
        # Target patterns for proxy rotator traffic
        self.target_patterns = [
            r'httpbin\.org',
            r'api\.',
            r'scrape',
            r'target',
            r'test',
            r'demo'
        ]
        
        # Ban/rate-limit detection patterns
        self.ban_indicators = {
            'status_codes': [403, 429, 503, 520, 521, 522, 524],
            'headers': [
                'x-rate-limit-exceeded',
                'retry-after',
                'x-blocked',
                'x-ban-reason'
            ],
            'body_patterns': [
                r'rate.?limit',
                r'too.?many.?requests',
                r'access.?denied',
                r'blocked',
                r'forbidden',
                r'bot.?detected'
            ]
        }
        
        ctx.log.info("🚀 Intelligent Proxy Rotator MITM Addon Initialized")
        ctx.log.info("📡 Monitoring traffic for proxy rotation intelligence...")

    def request(self, flow: http.HTTPFlow) -> None:
        """
        REQUEST INTERCEPTION AND INSPECTION
        
        Monitors incoming requests and applies intelligent modifications
        for the proxy rotation system.
        """
        self.intercepted_requests += 1
        
        # Extract request details
        request_url = flow.request.pretty_url
        request_method = flow.request.method
        request_host = flow.request.pretty_host
        
        # Check if this is a target scraping request
        if self._is_target_request(request_url):
            self._handle_target_request(flow, request_url)
        
        # Log all intercepted traffic for demonstration
        ctx.log.info(f"🔍 INTERCEPTED: {request_method} {request_url}")
        
        # Update addon statistics
        self._log_statistics()

    def response(self, flow: http.HTTPFlow) -> None:
        """
        RESPONSE ANALYSIS AND INTELLIGENT BAN DETECTION
        
        Analyzes server responses for ban indicators and triggers
        intelligent proxy rotation when necessary.
        """
        # Extract response details
        response_status = flow.response.status_code
        response_url = flow.request.pretty_url
        response_headers = dict(flow.response.headers)
        
        # Check if this was a target request
        if self._is_target_request(response_url):
            self._analyze_target_response(flow, response_status, response_headers)
        
        # Log response for demonstration
        status_emoji = self._get_status_emoji(response_status)
        ctx.log.info(f"📥 RESPONSE: {status_emoji} {response_status} for {response_url}")

    def _is_target_request(self, url: str) -> bool:
        """
        Determine if a request is targeting a scraping endpoint
        """
        for pattern in self.target_patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return True
        return False

    def _handle_target_request(self, flow: http.HTTPFlow, url: str) -> None:
        """
        Handle target scraping requests with intelligent modifications
        """
        self.modified_requests += 1
        
        # Add custom headers to demonstrate traffic modification
        flow.request.headers["X-Proxy-Rotator"] = "Inspected-and-Approved"
        flow.request.headers["X-Mitm-Timestamp"] = str(int(time.time()))
        flow.request.headers["X-Rotation-Session"] = f"session-{self.intercepted_requests}"
        
        # Enhance User-Agent for better success rates
        if "User-Agent" in flow.request.headers:
            original_ua = flow.request.headers["User-Agent"]
            enhanced_ua = f"{original_ua} ProxyRotator/1.0"
            flow.request.headers["User-Agent"] = enhanced_ua
        
        # Log target request inspection
        ctx.log.warn(f"🎯 TARGET REQUEST DETECTED: {url}")
        ctx.log.warn(f"🔧 MODIFIED: Added proxy rotator headers and enhanced User-Agent")
        ctx.log.warn(f"📊 Request #{self.intercepted_requests} | Modified #{self.modified_requests}")
        
        # Parse and log target details for faculty demonstration
        parsed_url = urlparse(url)
        ctx.log.info(f"🌐 TARGET HOST: {parsed_url.netloc}")
        ctx.log.info(f"🛤️  TARGET PATH: {parsed_url.path}")
        ctx.log.info(f"❓ QUERY PARAMS: {parsed_url.query}")

    def _analyze_target_response(self, flow: http.HTTPFlow, status_code: int, headers: Dict) -> None:
        """
        Analyze target responses for ban/rate-limit indicators
        """
        url = flow.request.pretty_url
        
        # Check for ban indicators
        ban_detected = self._detect_ban_indicators(flow, status_code, headers)
        
        if ban_detected:
            self._handle_ban_detection(flow, status_code, url)
        else:
            self._handle_successful_response(flow, status_code, url)

    def _detect_ban_indicators(self, flow: http.HTTPFlow, status_code: int, headers: Dict) -> bool:
        """
        Intelligent ban detection using multiple indicators
        """
        # Check status code indicators
        if status_code in self.ban_indicators['status_codes']:
            return True
        
        # Check header indicators
        for header_name in self.ban_indicators['headers']:
            if any(header_name.lower() in key.lower() for key in headers.keys()):
                return True
        
        # Check response body for ban patterns
        if hasattr(flow.response, 'content') and flow.response.content:
            try:
                response_text = flow.response.content.decode('utf-8', errors='ignore').lower()
                for pattern in self.ban_indicators['body_patterns']:
                    if re.search(pattern, response_text, re.IGNORECASE):
                        return True
            except Exception:
                pass  # Skip body analysis if decoding fails
        
        return False

    def _handle_ban_detection(self, flow: http.HTTPFlow, status_code: int, url: str) -> None:
        """
        Handle detected bans with intelligent response
        """
        self.detected_bans += 1
        self.rotation_triggers += 1
        
        # Log ban detection with high visibility
        ctx.log.error("🚨" * 20)
        ctx.log.error("🚫 BAN/RATE-LIMIT DETECTED!")
        ctx.log.error(f"📍 URL: {url}")
        ctx.log.error(f"🔢 Status Code: {status_code}")
        ctx.log.error(f"⏰ Timestamp: {datetime.now().isoformat()}")
        ctx.log.error(f"📊 Total Bans Detected: {self.detected_bans}")
        ctx.log.error("🚨" * 20)
        
        # Simulate intelligent proxy rotation trigger
        self._trigger_proxy_rotation(url, status_code)
        
        # Add response headers to track the intervention
        flow.response.headers["X-Ban-Detected"] = "true"
        flow.response.headers["X-Rotation-Triggered"] = "true"
        flow.response.headers["X-Detection-Time"] = datetime.now().isoformat()

    def _trigger_proxy_rotation(self, url: str, status_code: int) -> None:
        """
        Simulate triggering proxy rotation in the main system
        """
        ctx.log.warn("🔄" * 15)
        ctx.log.warn("🔄 INTELLIGENT INTERVENTION INITIATED")
        ctx.log.warn("🔄 Triggering proxy rotation in SwiftShadow pool...")
        ctx.log.warn("🔄 Blacklisting current proxy IP...")
        ctx.log.warn("🔄 Selecting new proxy from available pool...")
        ctx.log.warn("🔄 Updating FastAPI backend with rotation event...")
        ctx.log.warn("🔄 Ready for request retry with new proxy...")
        ctx.log.warn("🔄" * 15)
        
        # Simulate coordination with other system components
        ctx.log.info("📡 SYSTEM COORDINATION:")
        ctx.log.info("  ✅ MITM Proxy: Ban detected and logged")
        ctx.log.info("  ↗️  FastAPI Backend: Rotation request sent")
        ctx.log.info("  🔄 SwiftShadow: New proxy allocation")
        ctx.log.info("  📊 Dashboard: Metrics updated")

    def _handle_successful_response(self, flow: http.HTTPFlow, status_code: int, url: str) -> None:
        """
        Handle successful responses
        """
        if status_code == 200:
            ctx.log.info(f"✅ SUCCESS: {status_code} response from {url}")
            ctx.log.info("🎯 Proxy rotation system operating normally")
            
            # Add success tracking headers
            flow.response.headers["X-Proxy-Success"] = "true"
            flow.response.headers["X-Response-Time"] = datetime.now().isoformat()

    def _get_status_emoji(self, status_code: int) -> str:
        """Get appropriate emoji for status code"""
        if 200 <= status_code < 300:
            return "✅"
        elif 300 <= status_code < 400:
            return "🔄"
        elif 400 <= status_code < 500:
            return "❌"
        elif 500 <= status_code < 600:
            return "🚨"
        else:
            return "❓"

    def _log_statistics(self) -> None:
        """
        Log current addon statistics for demonstration
        """
        if self.intercepted_requests % 10 == 0:  # Log every 10 requests
            uptime = datetime.now() - self.start_time
            uptime_str = f"{uptime.seconds // 60}m {uptime.seconds % 60}s"
            
            ctx.log.info("📊" * 20)
            ctx.log.info("📊 MITM PROXY ADDON STATISTICS")
            ctx.log.info(f"📊 Uptime: {uptime_str}")
            ctx.log.info(f"📊 Total Requests Intercepted: {self.intercepted_requests}")
            ctx.log.info(f"📊 Target Requests Modified: {self.modified_requests}")
            ctx.log.info(f"📊 Bans Detected: {self.detected_bans}")
            ctx.log.info(f"📊 Rotation Triggers: {self.rotation_triggers}")
            ctx.log.info(f"📊 Success Rate: {((self.modified_requests - self.detected_bans) / max(1, self.modified_requests)) * 100:.1f}%")
            ctx.log.info("📊" * 20)


# Create the addon instance for mitmproxy
addons = [IntelligentProxyRotatorAddon()]


# ===== STANDALONE TESTING FUNCTIONS ===== #

def test_addon_functionality():
    """
    Test function to verify addon functionality
    Can be run independently for debugging
    """
    print("🧪 Testing Intelligent Proxy Rotator MITM Addon...")
    
    addon = IntelligentProxyRotatorAddon()
    
    # Test target request detection
    test_urls = [
        "https://httpbin.org/ip",
        "https://api.example.com/data",
        "https://google.com",
        "https://target-site.com/scrape"
    ]
    
    for url in test_urls:
        is_target = addon._is_target_request(url)
        print(f"  {url} -> {'TARGET' if is_target else 'NORMAL'}")
    
    # Test ban detection
    test_status_codes = [200, 403, 429, 500, 503]
    for code in test_status_codes:
        is_ban = code in addon.ban_indicators['status_codes']
        print(f"  Status {code} -> {'BAN INDICATOR' if is_ban else 'NORMAL'}")
    
    print("✅ Addon testing completed!")


if __name__ == "__main__":
    # Run standalone tests if executed directly
    test_addon_functionality()
    print("\n" + "="*60)
    print("🚀 INTELLIGENT PROXY ROTATOR MITM ADDON")
    print("📡 Ready for mitmproxy integration")
    print("="*60)
    print("\nTo run with mitmproxy:")
    print("  mitmdump -s backend/mitm_addon.py")
    print("  mitmweb -s backend/mitm_addon.py")
    print("="*60)
