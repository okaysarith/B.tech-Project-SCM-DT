# backend/app/services/adt_service.py
# This connects to Azure Digital Twins - the real digital twin service

from azure.identity import ClientSecretCredential
from azure.digitaltwins.core import DigitalTwinsClient
from typing import List, Dict, Any, Optional
import asyncio
import logging
from datetime import datetime

from app.config import settings
from app.models import DigitalTwin, TwinType

logger = logging.getLogger(__name__)

class ADTService:
    """Service for interacting with Azure Digital Twins"""
    
    def __init__(self):
        self.client: Optional[DigitalTwinsClient] = None
        self._initialized = False

    async def initialize(self):
        """Set up connection to Azure Digital Twins"""
        if self._initialized:
            return
            
        try:
            # Create credentials using your Azure app registration
            credential = ClientSecretCredential(
                tenant_id=settings.AZURE_TENANT_ID,
                client_id=settings.AZURE_CLIENT_ID,
                client_secret=settings.AZURE_CLIENT_SECRET
            )
            
            # Create the client
            self.client = DigitalTwinsClient(
                settings.AZURE_DIGITAL_TWINS_URL,
                credential
            )
            
            self._initialized = True
            logger.info("Azure Digital Twins service initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize ADT service: {str(e)}")
            # For now, we'll use mock data if Azure fails
            await self._initialize_mock_data()

    async def _initialize_mock_data(self):
        """Initialize with mock data (like your original adt.js)"""
        # This recreates your JavaScript data in Python
        self._mock_twins = [
            {
                "id": "CA44220",
                "type": TwinType.FACTORY,
                "name": "South America Factory",
                "model_id": "dtmi:supplychaindt:Factory;1",
                "properties": {
                    "efficiency": 91,
                    "openorders": 54,
                    "reliability": 92,
                    "location": "South America"
                },
                "telemetry": {
                    "temperature": 25.0,
                    "humidity": 45.0,
                    "efficiency": 91.0,
                    "timestamp": datetime.utcnow()
                }
            },
            {
                "id": "CA44210", 
                "type": TwinType.FACTORY,
                "name": "Pakistan Factory",
                "model_id": "dtmi:supplychaindt:Factory;1",
                "properties": {
                    "efficiency": 91,
                    "openorders": 63,
                    "reliability": 90,
                    "location": "Pakistan"
                },
                "telemetry": {
                    "temperature": 28.0,
                    "humidity": 50.0,
                    "efficiency": 91.0,
                    "timestamp": datetime.utcnow()
                }
            }
            # Add more twins based on your adt.js data
        ]
        self._initialized = True
        logger.info("Mock data initialized")

    async def get_dashboard_twins(self) -> Dict[str, List[DigitalTwin]]:
        """Get all twins organized by type for dashboard display"""
        if not self._initialized:
            await self.initialize()
            
        try:
            if hasattr(self, '_mock_twins'):
                # Using mock data
                factories = [t for t in self._mock_twins if t["type"] == TwinType.FACTORY]
                shipments = [t for t in self._mock_twins if t["type"] == TwinType.SHIPMENT]
                retailers = [t for t in self._mock_twins if t["type"] == TwinType.RETAILER]
                
                return {
                    "factories": [self._parse_twin_data(f) for f in factories],
                    "shipments": [self._parse_twin_data(s) for s in shipments],
                    "retailers": [self._parse_twin_data(r) for r in retailers]
                }
            else:
                # Using real Azure Digital Twins
                factory_query = "SELECT * FROM digitaltwins WHERE IS_OF_MODEL('dtmi:supplychaindt:Factory;1')"
                # Execute query and return results
                # ... Azure query logic here
                
        except Exception as e:
            logger.error(f"Error retrieving dashboard twins: {str(e)}")
            raise

    def _parse_twin_data(self, twin_data: dict) -> DigitalTwin:#_object_name means helper methods
        """Convert raw twin data into our DigitalTwin model"""
        return DigitalTwin(
            id=twin_data["id"],
            type=twin_data["type"],
            name=twin_data["name"],
            model_id=twin_data["model_id"],
            properties=twin_data["properties"],
            telemetry=twin_data.get("telemetry")
        )

# Create singleton instance (only one instance of this service)
adt_service = ADTService()
