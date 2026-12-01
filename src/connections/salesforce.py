from simple_salesforce import Salesforce
import os

class SalesforceConnection:
    def __init__(self):
        self.username = os.getenv("SF_USERNAME")
        self.consumer_key = os.getenv("SF_CONSUMER_KEY")
        self.private_key_path = os.getenv("SF_PRIVATE_KEY_PATH")
        self.sf = None

        if not all([self.username, self.consumer_key, self.private_key_path]):
            raise ValueError("Missing Salesforce credentials. Please set SF_USERNAME, SF_CONSUMER_KEY, and SF_PRIVATE_KEY_PATH environment variables.")

    def login(self) -> Salesforce:        # 2. Authenticate via JWT
        sf = Salesforce(
            username=self.username,
            consumer_key=self.consumer_key,
            privatekey_file=self.private_key_path,
            # Use 'test' if connecting to a Sandbox; omit or use 'login' for Production
            domain="login" 
        )
        self.sf = sf
        return self.sf