
import os
from dataclasses import dataclass
from urllib.parse import quote

from azure.identity import ManagedIdentityCredential
from azure.keyvault.secrets import SecretClient


@dataclass
class Settings:

    # Application configuration
    PORT: int = int(os.getenv("PORT", "8000"))

    # Azure Key Vault configuration
    KEY_VAULT_URL: str = os.getenv("KEY_VAULT_URL", "")

    # Key Vault secret names
    DB_USERNAME_SECRET_NAME: str = os.getenv(
        "DB_USERNAME_SECRET_NAME", "DB-Username"
    )

    DB_PASSWORD_SECRET_NAME: str = os.getenv(
        "DB_PASSWORD_SECRET_NAME", "DB-Password"
    )

    # PostgreSQL configuration (non-secret values)
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
    DB_NAME: str = os.getenv("DB_NAME", "axion_db")

    # Will be populated from Key Vault
    DATABASE_URL: str = ""

    def load_database_url(self):

        if not self.KEY_VAULT_URL:
            raise ValueError("KEY_VAULT_URL environment variable is missing")

        credential = ManagedIdentityCredential()
        client = None

        try:
            client = SecretClient(
                vault_url=self.KEY_VAULT_URL,
                credential=credential
            )

            # Retrieve username and password from Key Vault
            username = client.get_secret(
                self.DB_USERNAME_SECRET_NAME
            ).value

            password = client.get_secret(
                self.DB_PASSWORD_SECRET_NAME
            ).value

            if not username or not password:
                raise ValueError("Database credentials are empty")

            # URL encode credentials to handle special characters
            encoded_username = quote(username, safe="")
            encoded_password = quote(password, safe="")

            self.DATABASE_URL = (
                f"postgresql://{encoded_username}:{encoded_password}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )

            print("Database credentials successfully retrieved from Key Vault")

        finally:
            if client:
                client.close()
            credential.close()


settings = Settings()
