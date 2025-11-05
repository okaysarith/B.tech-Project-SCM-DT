import azure.functions as func
import json
import logging



app = func.FunctionApp()
event_mappings = {
    "microsoft.iot.telemetry": "telemetry",
    "microsoft.digitaltwins.twin.update": "twin-update"
}

@app.function_name(name="negotiate")
@app.route(route="negotiate", methods=["GET", "POST"], auth_level=func.AuthLevel.ANONYMOUS)
@app.generic_input_binding(
    arg_name="connectionInfo", 
    type="signalRConnectionInfo",
    hub_name="dttelemetry", 
    connection_string_setting="AzureSignalRConnectionString"
)
def negotiate(req: func.HttpRequest, connectionInfo: str) -> func.HttpResponse:
    """negotiate function to get SignalR connection info"""
    logging.info("Negotiate function is called")

    try:
        # connectionInfo is already a JSON string from the binding
        return func.HttpResponse(
            connectionInfo,
            status_code=200,
            mimetype="application/json"
        )
    except Exception as e:
        logging.error(f"Error in negotiate function: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )

@app.function_name(name="broadcastMessage")
@app.event_grid_trigger(arg_name="event")
@app.generic_output_binding(
    arg_name="signalRMessages",
    type="signalR",
    hub_name="dttelemetry",
    connection_string_setting="AzureSignalRConnectionString"
)
def broadcast_message(event: func.EventGridEvent, signalRMessages: func.Out[str]) -> None:

    """Broadcast msg to all connected clients"""
    logging.info("Broadcasting message to all clients")

    try:
        event_type = event.event_type.lower()
        event_data = event.get_json()

        logging.info(f'Event Grid data: {event_data}')

        target = event_mappings.get(event_type)
        if not target:
            logging.info(f"Unrecognized event type:{event_type}")
            return

        # Parse the data payload
        if isinstance(event_data, str):
            data = json.loads(event_data)
        else:
            data = event_data


        topic_parts = event.topic.split("/")   
        dt_name = topic_parts[-1] if topic_parts else ""

        dt_id = event.subject

        logging.info(f"Received event from {dt_name} for {dt_id} with content {data}")

        # Creating a signal R message
        signalr_message = {
            "target": target,
            "arguments": [{
                "dtId": dt_id,
                "dtName": dt_name,
                "eventType": event_type,
                "data": data,
                "timestamp": event.event_time.isoformat() if hasattr(event, 'event_time') else None
            }]
        }

        signalRMessages.set(json.dumps(signalr_message))

        logging.info(f"Successfully broadcasted message to SignalR for twin: {dt_id}")

    except Exception as e:
        logging.error(f'Error decoding message body: {str(e)}')
        return