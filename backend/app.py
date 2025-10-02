"""
INTELLIGENT PROXY ROTATOR DASHBOARD
FastAPI Backend Server

Main application server providing REST API endpoints for proxy rotation,
system monitoring, and request simulation functionality.
"""

import uvicorn
from datetime import datetime
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Import local modules
from .models import ScrapeRequest, ScrapeResponse, SystemStatusResponse
from .proxy_manager import ProxyManager


# ===== APPLICATION INITIALIZATION ===== #

app = FastAPI(
    title="Intelligent Proxy Rotator API",
    description="FastAPI backend for dynamic proxy rotation and web scraping management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ===== CORS MIDDLEWARE CONFIGURATION ===== #
# Critical for frontend-backend communication across different ports

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# ===== GLOBAL INSTANCES ===== #

# Initialize the proxy manager
proxy_manager = ProxyManager()

# Store application start time
app_start_time = datetime.now()


# ===== UTILITY FUNCTIONS ===== #

def get_app_uptime() -> str:
    """Calculate and return application uptime"""
    uptime = datetime.now() - app_start_time
    hours = uptime.seconds // 3600
    minutes = (uptime.seconds % 3600) // 60
    return f"{hours}h {minutes}m"


# ===== API ENDPOINTS ===== #

@app.get("/", response_model=SystemStatusResponse)
async def read_root():
    """
    Root endpoint - Returns basic system status and version information
    """
    return SystemStatusResponse(
        status="Proxy Rotator Backend Online",
        version="1.0",
        uptime=get_app_uptime(),
        active_proxies=len(proxy_manager.get_available_proxies())
    )


@app.get("/api/status", response_model=dict)
async def get_system_status():
    """
    Get detailed system status including metrics and proxy information
    """
    try:
        status_data = proxy_manager.get_system_status()
        status_data.update({
            "backend_uptime": get_app_uptime(),
            "api_version": "1.0",
            "timestamp": datetime.now().isoformat()
        })
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=status_data
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve system status: {str(e)}"
        )


@app.post("/api/scrape_url", response_model=ScrapeResponse)
async def scrape_url(request: ScrapeRequest):
    """
    Core endpoint - Execute proxy rotation and simulate request to target URL
    
    Args:
        request: ScrapeRequest containing target_url
        
    Returns:
        ScrapeResponse with operation results
    """
    try:
        # Validate target URL
        if not request.target_url or not request.target_url.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Target URL cannot be empty"
            )
        
        target_url = request.target_url.strip()
        
        # Validate URL format (basic check)
        if not (target_url.startswith('http://') or target_url.startswith('https://')):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Target URL must start with http:// or https://"
            )
        
        # Execute proxy rotation and request simulation
        success, message, rotated_ip = proxy_manager.execute_rotation(target_url)
        
        # Return appropriate response
        return ScrapeResponse(
            success=success,
            message=message,
            rotated_ip=rotated_ip
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error during proxy rotation: {str(e)}"
        )


@app.get("/api/metrics", response_model=dict)
async def get_metrics():
    """
    Get current system metrics for dashboard display
    """
    try:
        metrics = proxy_manager.get_system_status()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "current_ip": metrics["current_ip"],
                "rotation_count": metrics["rotation_count"],
                "success_rate": metrics["success_rate"],
                "active_proxies": metrics["active_proxies"],
                "blocked_count": metrics["blocked_count"],
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve metrics: {str(e)}"
        )


@app.get("/api/blocked-list", response_model=dict)
async def get_blocked_list():
    """
    Get list of recently blocked IPs and failed requests
    """
    try:
        blocked_requests = proxy_manager.get_blocked_list()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "blocked_requests": blocked_requests,
                "total_blocked": len(blocked_requests),
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve blocked list: {str(e)}"
        )


@app.post("/api/clear-blocked", response_model=dict)
async def clear_blocked_ips():
    """
    Clear the blocked IP list and reset proxy pool
    """
    try:
        cleared_count = proxy_manager.clear_blocked_ips()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": f"Successfully cleared {cleared_count} blocked IPs",
                "cleared_count": cleared_count,
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear blocked IPs: {str(e)}"
        )


@app.get("/api/health", response_model=dict)
async def health_check():
    """
    Simple health check endpoint for monitoring
    """
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "uptime": get_app_uptime(),
            "proxy_manager_status": "active"
        }
    )


@app.get("/api/proxy-list", response_model=dict)
async def get_proxy_list():
    """Get list of all proxies with their status"""
    try:
        available_proxies = proxy_manager.get_available_proxies()
        
        proxy_list = []
        for proxy in proxy_manager.mock_proxy_pool:
            status = "available"
            if proxy in proxy_manager.blacklist:
                status = "blocked"
            elif proxy == proxy_manager.last_rotated_ip:
                status = "active"
                
            proxy_list.append({
                "proxy": proxy,
                "status": status
            })
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"proxies": proxy_list}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve proxy list: {str(e)}"
        )


# ===== ERROR HANDLERS ===== #

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors with custom JSON response"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Endpoint not found",
            "message": f"The requested endpoint {request.url.path} was not found",
            "available_endpoints": [
                "/",
                "/api/status",
                "/api/scrape_url",
                "/api/metrics",
                "/api/blocked-list",
                "/api/clear-blocked",
                "/api/health"
            ]
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors with custom JSON response"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please try again later.",
            "timestamp": datetime.now().isoformat()
        }
    )


# ===== APPLICATION STARTUP ===== #

@app.on_event("startup")
async def startup_event():
    """Execute startup tasks"""
    print("🚀 Intelligent Proxy Rotator Backend Starting...")
    print(f"📡 API Documentation available at: http://localhost:8000/docs")
    print(f"🔄 Proxy Manager initialized with {len(proxy_manager.get_available_proxies())} proxies")
    print("✅ Backend server ready for requests")


@app.on_event("shutdown")
async def shutdown_event():
    """Execute cleanup tasks on shutdown"""
    print("🛑 Intelligent Proxy Rotator Backend Shutting Down...")
    print("✅ Cleanup completed")


# ===== SERVER RUNNER ===== #

if __name__ == "__main__":
    print("=" * 60)
    print("🎯 INTELLIGENT PROXY ROTATOR DASHBOARD")
    print("📊 FastAPI Backend Server")
    print("=" * 60)
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Enable auto-reload for development
        log_level="info",
        access_log=True
    )
