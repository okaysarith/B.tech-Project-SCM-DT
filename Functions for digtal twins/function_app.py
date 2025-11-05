import azure.functions as func
from app.SignalR.negotiate import negotiate_handler
from app.SignalR.broadcast import broadcast_handler
from app.SignalR.health import health_handler
from app.iot_ingest.process_telemetry import process_telemetry_handler
from app.iot_ingest.process_eventgrid import process_supply_chain_eventgrid_handler

app = func.FunctionApp()

# ---- SignalR
@app.function_name(name="negotiate")
@app.route(route="negotiate", methods=["GET", "POST"], auth_level=func.AuthLevel.ANONYMOUS)
@app.generic_input_binding(arg_name="connectionInfo", type="signalRConnectionInfo",
    hub_name="dttelemetry", connection_string_setting="AzureSignalRConnectionString")
def negotiate(req: func.HttpRequest, connectionInfo: str) -> func.HttpResponse:
    return negotiate_handler(req, connectionInfo)

@app.function_name(name="broadcast")
@app.event_grid_trigger(arg_name="event")
@app.generic_output_binding(arg_name="signalRMessages", type="signalR", hub_name="dttelemetry",
    connection_string_setting="AzureSignalRConnectionString")
def broadcast(event: func.EventGridEvent, signalRMessages: func.Out[str]) -> None:
    broadcast_handler(event, signalRMessages)

# ---- IoT Ingest
@app.function_name(name="Health")
@app.route(route="healthify", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    return health_handler(req)

@app.function_name(name="ProcessTelemetry")
@app.route(route="process", methods=["POST"])
def process_telemetry(req: func.HttpRequest) -> func.HttpResponse:
    return process_telemetry_handler(req)

@app.function_name(name="ProcessSupplyChainTelemetry")
@app.event_grid_trigger(arg_name="event")
def process_supply_chain_telemetry(event: func.EventGridEvent) -> None:
    process_supply_chain_eventgrid_handler(event)