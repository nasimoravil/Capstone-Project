"""
API Schema Definitions for Intelligent Proxy Rotator
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional


class ScrapeRequest(BaseModel):
    """Schema for proxy rotation requests"""
    target_url: str = Field(..., description="The target URL for logging purposes", min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "target_url": "https://example.com"
            }
        }


class ScrapeResponse(BaseModel):
    """Schema for proxy rotation operation responses"""
    success: bool = Field(..., description="Whether the proxy rotation was successful")
    message: str = Field(..., description="Detailed message about the rotation operation")
    rotated_ip: str = Field(..., description="The IP address that was rotated to")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Proxy rotation successful",
                "rotated_ip": "192.168.1.105"
            }
        }


class SystemStatusResponse(BaseModel):
    """Schema for system status responses"""
    status: str = Field(..., description="Current system status")
    version: str = Field(..., description="API version")
    uptime: Optional[str] = Field(None, description="System uptime")
    active_proxies: Optional[int] = Field(None, description="Number of active proxies")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "Proxy Rotator Backend Online",
                "version": "1.0",
                "uptime": "2h 34m",
                "active_proxies": 15
            }
        }
