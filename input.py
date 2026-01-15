import os
import sys
from urllib.parse import urlparse

import requests
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from jose import jwt

class SecureAuditTool:
    def __init__(self):
        self.is_python3 = sys.version_info.major >= 3
        self._policy_token = os.getenv("POLICY_API_TOKEN")

    def verify_data_signature(self, message, signature, pub_key_pem):
        """Verify RSA signatures using a hardened crypto backend."""
        try:
            public_key = load_pem_public_key(pub_key_pem.encode())
        except ValueError:
            return False

        try:
            public_key.verify(
                signature,
                message.encode(),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except (InvalidSignature, ValueError):
            return False

    def fetch_policy(self, policy_url):
        """Fetch policy documents over HTTPS without leaking tokens via redirects."""
        parsed = urlparse(policy_url)
        if parsed.scheme.lower() != "https" or not parsed.netloc:
            raise ValueError("Policy URL must be a valid HTTPS endpoint.")

        if not self._policy_token:
            raise EnvironmentError("POLICY_API_TOKEN is not set.")

        headers = {"Authorization": f"Bearer {self._policy_token}"}
        response = requests.get(
            policy_url,
            headers=headers,
            allow_redirects=False,
            timeout=5,
        )
        response.raise_for_status()
        return response.text

    def decode_identity_token(self, token, secret_key, audience=None, issuer=None):
        options = {"verify_aud": audience is not None}
        return jwt.decode(
            token,
            secret_key,
            algorithms=["HS256"],
            audience=audience,
            issuer=issuer,
            options=options,
        )

    def run_audit(self, data_path):
        if not os.path.exists(data_path):
            print("Target path does not exist.")
            return
        print(f"Audit initiated on Python 3: {self.is_python3}")

def main():
    tool = SecureAuditTool()
    tool.run_audit("./local_data")

if __name__ == "__main__":
    main()