import platform
import psutil
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="Infrastructure Health Monitor",
    description="Real-time system health and resource monitoring API with automated CI/CD deployment.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str


class MetricsResponse(BaseModel):
    cpu_percent: float
    memory_percent: float
    memory_available_mb: float
    disk_percent: float
    disk_free_gb: float
    uptime_seconds: float
    platform: str


class ServiceStatus(BaseModel):
    service: str
    status: str
    cpu_percent: float
    memory_percent: float
    timestamp: str


@app.get("/", tags=["Info"])
def root():
    return {
        "service": "Infrastructure Health Monitor",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics",
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/metrics", response_model=MetricsResponse, tags=["Metrics"])
def get_metrics():
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    boot_time = psutil.boot_time()
    uptime = datetime.now(timezone.utc).timestamp() - boot_time

    return MetricsResponse(
        cpu_percent=psutil.cpu_percent(interval=1),
        memory_percent=memory.percent,
        memory_available_mb=round(memory.available / (1024 * 1024), 2),
        disk_percent=disk.percent,
        disk_free_gb=round(disk.free / (1024 * 1024 * 1024), 2),
        uptime_seconds=round(uptime, 2),
        platform=platform.system(),
    )


@app.get("/status", response_model=ServiceStatus, tags=["Health"])
def get_status():
    memory = psutil.virtual_memory()
    return ServiceStatus(
        service="infrastructure-health-monitor",
        status="running",
        cpu_percent=psutil.cpu_percent(interval=1),
        memory_percent=memory.percent,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
