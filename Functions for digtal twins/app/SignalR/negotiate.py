# app/signalr/negotiate.py
"""
SignalR negotiate handler
Returns connection info (URL + token) to clients
"""

import azure.functions as func
import logging

logger = logging.getLogger(__name__)


def negotiate_handler(req: func.HttpRequest, connectionInfo: str) -> func.HttpResponse:
    
    logger.info("SignalR negotiate called")
    
    return func.HttpResponse(
        connectionInfo,
        status_code=200,
        mimetype="application/json"
    )
