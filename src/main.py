from connections.salesforce import SalesforceConnection
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

def main():
    # Authenticate and establish the connection
    sf = SalesforceConnection().login()

    print(sf.query("SELECT Id, Name FROM User LIMIT 5"))


if __name__ == "__main__":
    main()