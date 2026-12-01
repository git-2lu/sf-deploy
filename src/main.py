from pathlib import Path
import json
from simple_salesforce import Salesforce
from dotenv import load_dotenv
import os
import sys
load_dotenv()  # Load environment variables from .env file

def check_env_vars():
    required_vars = ["SF_USERNAME", "SF_CONSUMER_KEY", "SF_PRIVATE_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        raise EnvironmentError(f"Missing required environment variables: {', '.join(missing_vars)}")

def main():
    check_env_vars()
    changed_files = [f for f in sys.argv[1:] if f.endswith(".json")]
    if not changed_files:
        print("No JSON record files to process.")
        return

    sf = Salesforce(
        username=os.getenv("SF_USERNAME"),
        consumer_key=os.getenv("SF_CONSUMER_KEY"),
        privatekey=os.getenv("SF_PRIVATE_KEY").replace("\\n", "\n"),
        # Use 'test' if connecting to a Sandbox; omit or use 'login' for Production
        domain="login" 
    )

    external_id_field = "lookup_key__c"

    for filepath in changed_files:
        path = Path(filepath)
        obj_name = path.parent.name  # e.g., 'myObject__c' from 'records/myObject__c/KEY-001.json'

        # 1. File exists -> Added or Modified -> Upsert
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                record = json.load(f)

            external_id_value = record.pop(external_id_field)
            status_code = sf.__getattr__(obj_name).upsert(
                f"{external_id_field}/{external_id_value}",
                record
            )
            action = "Created" if status_code == 201 else "Updated"
            print(f"[{action}] {obj_name} ({external_id_value}) -> HTTP {status_code}")

        # 2. File missing -> Deleted in Git -> Delete in Salesforce
        else:
            external_id_value = path.stem  # Filename without .json (must match lookup_key__c)
            query = f"SELECT Id FROM {obj_name} WHERE {external_id_field} = '{external_id_value}' LIMIT 1"
            res = sf.query(query)

            if res["totalSize"] > 0:
                sf_id = res["records"][0]["Id"]
                status_code = sf.__getattr__(obj_name).delete(sf_id)
                print(f"[Deleted] {obj_name} ({external_id_value} / {sf_id}) -> HTTP {status_code}")
            else:
                print(f"[Skipped Delete] {obj_name} ({external_id_value}) not found in Salesforce.")



if __name__ == "__main__":
    main()
