import os
import uuid
from datetime import datetime, timezone
import azure.functions as func
from azure.data.tables import TableClient

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

@app.route(route="log_request", methods=["POST"])
def log_request(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
        user_name = data.get("user_name")
        system_name = data.get("system_name")
        reason = data.get("reason")

        if not all([user_name, system_name, reason]):
            return func.HttpResponse("Virhe: Pakollisia kenttiä puuttuu.", status_code=400)

        conn_str = os.environ["STORAGE_CONNECTION_STRING"]
        table_client = TableClient.from_connection_string(conn_str, table_name="AccessRequests")

        entity = {
            "PartitionKey": "ApprovedRequests",
            "RowKey": str(uuid.uuid4()),
            "UserName": user_name,
            "SystemName": system_name,
            "Reason": reason,
            "Status": "Approved",
            "ApprovedAt": datetime.now(timezone.utc).isoformat()
        }

        table_client.create_entity(entity=entity)

        return func.HttpResponse("Pyyntö tallennettu lokiin.", status_code=200)

    except ValueError:
        return func.HttpResponse("Virhe: Virheellinen JSON-muoto.", status_code=400)
    except Exception as e:
        return func.HttpResponse(f"Palvelinvirhe: {str(e)}", status_code=500)