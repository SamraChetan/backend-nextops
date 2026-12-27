
import logging
import uvicorn

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import (
    connect_db,
    disconnect_db,
    fetch_summary,
    fetch_devices,
    fetch_latest_telemetry,
    fetch_device_trends,
    fetch_throughput,
    fetch_top_anomalous_devices,
    fetch_regions_summary,
    fetch_alarms
)

from config import settings


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# Application startup and shutdown lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):

    try:
        # Startup
        logger.info("Starting NextOps Industrial API...")

        # Step 1: Retrieve credentials from Azure Key Vault
        logger.info("Retrieving PostgreSQL credentials from Azure Key Vault...")

        settings.load_database_url()

        logger.info("Key Vault credentials retrieved successfully.")

        # Step 2: Connect to PostgreSQL
        logger.info("Connecting to PostgreSQL...")

        await connect_db()

        logger.info("Database connected successfully.")
        logger.info("Application started successfully.")

        yield

    finally:
        # Shutdown
        logger.info("Application shutting down...")

        try:
            await disconnect_db()
            logger.info("Database disconnected successfully.")

        except Exception:
            logger.exception("Error while disconnecting database.")


# FastAPI application
app = FastAPI(
    title="NextOps Industrial - Telemetry Query Service",
    description=(
        "API for the NextOps Industrial thermal condition "
        "monitoring dashboard (12 Plant Subsystems)"
    ),
    version="2.0.0",
    lifespan=lifespan
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
@app.get("/api/v1")
async def root():
    return {
        "status": "OK",
        "message": "NextOps Industrial - Telemetry Query Service is running"
    }


# Health endpoint
@app.get("/health")
@app.get("/api/v1/health")
async def health():
    return {"status": "OK"}


# Dashboard summary
@app.get("/dashboard/summary")
@app.get("/api/v1/dashboard/summary")
async def get_summary():
    try:
        return await fetch_summary()
    except Exception:
        logger.exception("Failed to fetch dashboard summary")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch dashboard summary"
        )


# Devices
@app.get("/devices")
@app.get("/api/v1/devices")
async def get_devices():
    try:
        return await fetch_devices()
    except Exception:
        logger.exception("Failed to fetch devices")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch devices"
        )


# Latest device telemetry
@app.get("/devices/{device_id}/latest")
@app.get("/api/v1/devices/{device_id}/latest")
async def get_latest_device_data(device_id: str):
    try:
        data = await fetch_latest_telemetry(device_id)

        if not data:
            raise HTTPException(
                status_code=404,
                detail="No telemetry found"
            )

        return data

    except HTTPException:
        raise

    except Exception:
        logger.exception("Failed to fetch latest device telemetry")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch latest device telemetry"
        )


# Device trends
@app.get("/devices/{device_id}/trends")
@app.get("/api/v1/devices/{device_id}/trends")
async def get_device_trends(
    device_id: str,
    hours: int = Query(
        1,
        ge=1,
        description="Hours of history to fetch"
    )
):
    try:
        return await fetch_device_trends(device_id, hours)

    except Exception:
        logger.exception("Failed to fetch device trends")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch device trends"
        )


# Top anomalous devices
@app.get("/devices/top-anomalous")
@app.get("/api/v1/devices/top-anomalous")
async def get_top_anomalous():
    try:
        return await fetch_top_anomalous_devices()

    except Exception:
        logger.exception("Failed to fetch anomalous devices")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch anomalous devices"
        )


# Dashboard throughput
@app.get("/dashboard/throughput")
@app.get("/api/v1/dashboard/throughput")
async def get_throughput():
    try:
        return await fetch_throughput()

    except Exception:
        logger.exception("Failed to fetch throughput")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch throughput"
        )


# Dashboard regions
@app.get("/dashboard/regions")
@app.get("/api/v1/dashboard/regions")
async def get_regions():
    try:
        return await fetch_regions_summary()

    except Exception:
        logger.exception("Failed to fetch regions summary")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch regions summary"
        )


# Alarms
@app.get("/alarms")
@app.get("/api/v1/alarms")
async def get_alarms():
    try:
        return await fetch_alarms()

    except Exception:
        logger.exception("Failed to fetch alarms")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch alarms"
        )


# Application entry point
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=False
    )
