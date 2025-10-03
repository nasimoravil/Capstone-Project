"""
INTELLIGENT PROXY ROTATOR DASHBOARD
FastAPI Backend Server with Unified Proxy Management

Main application server providing REST API endpoints for unified proxy rotation,
system monitoring, and request simulation functionality.
"""

from datetime import datetime
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from models import ScrapeRequest, ScrapeResponse, SystemStatusResponse
from proxy_manager import UNIFIED_MANAGER

# Import for lifespan management
from contextlib import asynccontextmanager

app_start_time = None


# ===== APPLICATION LIFECYCLE ===== #


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    global app_start_time, UNIFIED_MANAGER

    # ===== STARTUP ===== #
    print("🚀 Unified Intelligent Proxy Rotator Backend Starting...")
    print("=" * 60)

    # Initialize application start time
    app_start_time = datetime.now()

    # Initialize the unified proxy manager
    print("🔄 Initializing Unified Proxy Manager...")
    await UNIFIED_MANAGER.initialize_swiftshadow()

    # Display startup information
    print("📡 API Documentation available at: http://localhost:8000/docs")
    print(
        f"🔄 Unified Proxy Manager initialized with {len(UNIFIED_MANAGER.get_available_proxies())} proxies"
    )
    print(
        f"🔍 Traffic inspection: {'Enabled' if UNIFIED_MANAGER.enable_traffic_inspection else 'Disabled'}"
    )
    print(
        f"📊 SwiftShadow integration: {'Enabled' if UNIFIED_MANAGER.swiftshadow else 'Disabled'}"
    )
    print(
        f"🌐 MITM Proxy integration: {'Available' if UNIFIED_MANAGER.enable_traffic_inspection else 'Disabled'}"
    )

    # Perform initial system health check
    health_status = UNIFIED_MANAGER.get_system_health()
    print(f"💚 System status: {health_status['status']}")
    print(f"📈 Initial success rate: {health_status['success_rate']}%")

    print("✅ Backend server ready for requests")
    print("=" * 60)

    # Yield control to the application
    yield

    # ===== SHUTDOWN ===== #
    print("🛑 Unified Intelligent Proxy Rotator Backend Shutting Down...")
    print("=" * 60)

    if UNIFIED_MANAGER:
        # Get final system statistics
        final_health = UNIFIED_MANAGER.get_system_health()
        print("📊 Final Statistics:")
        print(f"   - Total rotations: {final_health['rotation_count']}")
        print(f"   - Success rate: {final_health['success_rate']}%")
        print(f"   - Available proxies: {final_health['proxy_count']}")
        print(f"   - Blacklisted proxies: {final_health['blacklisted_count']}")

        # Perform cleanup operations
        print("🧹 Performing cleanup operations...")

        # Clear any temporary blacklists (optional - you might want to keep them)
        # cleared_count = UNIFIED_MANAGER.clear_blocked_ips()
        # print(f"   - Cleared {cleared_count} temporarily blacklisted proxies")

        # Log final system state
        print(f"💚 Final system status: {final_health['status']}")

        # Reset proxy manager reference
        UNIFIED_MANAGER = None

    print("✅ Cleanup completed successfully")
    print("=" * 60)


# ===== APPLICATION INITIALIZATION ===== #

app = FastAPI(
    title="Unified Intelligent Proxy Rotator API",
    description="FastAPI backend for unified proxy rotation and traffic inspection",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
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

# ===== UTILITY FUNCTIONS ===== #


def get_app_uptime() -> str:
    """Calculate and return application uptime"""
    if app_start_time is None:
        return "0h 0m"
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
    # Check if proxy manager is initialized
    if UNIFIED_MANAGER is None:
        return SystemStatusResponse(
            status="System Initializing",
            message="Proxy manager is starting up, please wait...",
            version="2.0",
            uptime=get_app_uptime(),
            active_proxies=0,
        )

    return SystemStatusResponse(
        status="Unified Proxy Rotator Backend Online",
        message="Welcome to the Unified Intelligent Proxy Rotator API",
        version="2.0",
        uptime=get_app_uptime(),
        active_proxies=len(UNIFIED_MANAGER.get_available_proxies()),
    )


@app.get("/api/status", response_model=dict)
async def get_system_status():
    """
    Get detailed system status including metrics and proxy information
    """
    try:
        # Check if proxy manager is initialized
        if UNIFIED_MANAGER is None:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "status": "System Initializing",
                    "message": "Proxy manager is starting up, please wait...",
                    "backend_uptime": get_app_uptime(),
                    "api_version": "2.0",
                    "timestamp": datetime.now().isoformat(),
                },
            )

        status_data = UNIFIED_MANAGER.get_system_status()
        status_data.update(
            {
                "backend_uptime": get_app_uptime(),
                "api_version": "2.0",
                "timestamp": datetime.now().isoformat(),
            }
        )

        return JSONResponse(status_code=status.HTTP_200_OK, content=status_data)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve system status: {str(e)}",
        )


@app.post("/api/rotate_proxy", response_model=ScrapeResponse)
async def rotate_proxy(request: ScrapeRequest):
    """
    Core endpoint - Execute proxy rotation without making any actual requests

    Args:
        request: ScrapeRequest containing target_url (used for logging only)

    Returns:
        ScrapeResponse with rotation results
    """
    try:
        # Check if proxy manager is initialized
        if UNIFIED_MANAGER is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Proxy manager is still initializing. Please wait a moment and try again.",
            )

        # Get target URL for logging (optional)
        target_url = (
            request.target_url.strip() if request.target_url else "proxy_rotation"
        )

        # Execute proxy rotation (no actual requests made)
        success, message, rotated_ip = UNIFIED_MANAGER.execute_rotation(target_url)

        # Return appropriate response
        return ScrapeResponse(success=success, message=message, rotated_ip=rotated_ip)

    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error during proxy rotation: {str(e)}",
        )


@app.get("/api/metrics", response_model=dict)
async def get_metrics():
    """
    Get current system metrics for dashboard display
    """
    try:
        metrics = UNIFIED_MANAGER.get_system_status()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "current_ip": metrics["last_rotated_ip"],
                "rotation_count": metrics["rotation_count"],
                "success_rate": metrics["success_rate"],
                "active_proxies": metrics["proxy_count"],
                "blocked_count": metrics["blacklisted_count"],
                "traffic_inspection_enabled": metrics["traffic_inspection_enabled"],
                "intercepted_requests": metrics["intercepted_requests"],
                "detected_bans": metrics["detected_bans"],
                "timestamp": datetime.now().isoformat(),
            },
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve metrics: {str(e)}",
        )


@app.get("/api/blocked-list", response_model=dict)
async def get_blocked_list():
    """
    Get list of recently blocked IPs and failed requests
    """
    try:
        blocked_requests = UNIFIED_MANAGER.get_blocked_list()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "blocked_requests": blocked_requests,
                "total_blocked": len(blocked_requests),
                "timestamp": datetime.now().isoformat(),
            },
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve blocked list: {str(e)}",
        )


@app.post("/api/clear-blocked", response_model=dict)
async def clear_blocked_ips():
    """
    Clear the blocked IP list and reset proxy pool
    """
    try:
        cleared_count = UNIFIED_MANAGER.clear_blocked_ips()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": f"Successfully cleared {cleared_count} blocked IPs",
                "cleared_count": cleared_count,
                "timestamp": datetime.now().isoformat(),
            },
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear blocked IPs: {str(e)}",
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
            "unified_UNIFIED_MANAGER_status": "active",
            "traffic_inspection_enabled": UNIFIED_MANAGER.enable_traffic_inspection,
        },
    )


@app.get("/api/proxy-list", response_model=dict)
async def get_proxy_list():
    """Get list of all proxies with their status"""
    try:
        available_proxies = UNIFIED_MANAGER.get_available_proxies()

        proxy_list = []
        for proxy in available_proxies:
            proxy_status = "available"
            if proxy in UNIFIED_MANAGER.blacklist:
                proxy_status = "blocked"
                reason = UNIFIED_MANAGER.blacklist_reasons.get(proxy, "Unknown")
            elif proxy in UNIFIED_MANAGER.permanent_blacklist:
                proxy_status = "permanently_blocked"
                reason = "Permanent failure"
            elif proxy == UNIFIED_MANAGER.last_rotated_ip:
                proxy_status = "active"
                reason = "Currently in use"
            else:
                reason = "Available"

            proxy_list.append(
                {"proxy": proxy, "status": proxy_status, "reason": reason}
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK, content={"proxies": proxy_list}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve proxy list: {str(e)}",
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
                "/api/rotate_proxy",
                "/api/metrics",
                "/api/blocked-list",
                "/api/clear-blocked",
                "/api/health",
                "/api/proxy-list",
            ],
        },
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors with custom JSON response"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please try again later.",
            "timestamp": datetime.now().isoformat(),
        },
    )
