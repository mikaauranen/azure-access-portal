import json
import logging
import os
import uuid
from datetime import datetime, timezone

import azure.functions as func
from azure.data.tables import TableClient
from azure.identity import DefaultAzureCredential

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

ALLOWED_STATUSES = {"Auto-Approved", "Approved", "Rejected"}


@app.route(route="log_request", methods=["POST"])
def log_request(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
        user_name = data.get("user_name")
        system_name = data.get("system_name")
        role = data.get("role")
        reason = data.get("reason")
        status = data.get("status")
        approver = data.get("approver") or "System"

        if not all([user_name, system_name, role, reason, status]):
            return func.HttpResponse("Virhe: Pakollisia kenttiä puuttuu.", status_code=400)

        if status not in ALLOWED_STATUSES:
            return func.HttpResponse("Virhe: Virheellinen status.", status_code=400)

        endpoint = os.environ["TABLE_ENDPOINT"]
        credential = DefaultAzureCredential()
        table_client = TableClient(
            endpoint=endpoint,
            table_name="AccessRequests",
            credential=credential
        )

        request_id = str(uuid.uuid4())
        entity = {
            "PartitionKey": "AccessRequests",
            "RowKey": request_id,
            "UserName": user_name,
            "SystemName": system_name,
            "Role": role,
            "Reason": reason,
            "Status": status,
            "Approver": approver,
            "ProcessedAt": datetime.now(timezone.utc).isoformat()
        }

        table_client.create_entity(entity=entity)
        logging.info("Pyyntö tallennettu: %s | %s | %s", user_name, role, status)

        return func.HttpResponse(
            json.dumps({"message": "Pyyntö tallennettu lokiin.", "request_id": request_id}, ensure_ascii=False),
            status_code=200,
            mimetype="application/json"
        )

    except ValueError:
        return func.HttpResponse("Virhe: Virheellinen JSON-muoto.", status_code=400)
    except Exception:
        logging.exception("Virhe pyynnön tallennuksessa Table Storageen.")
        return func.HttpResponse("Sisäinen palvelinvirhe.", status_code=500)