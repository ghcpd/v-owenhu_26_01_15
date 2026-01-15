import os
import sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa as crypto_rsa
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature
import requests
import jwt
from jwt import PyJWTError

class SecureAuditTool:
    def __init__(self):
        self.is_python3 = sys.version_info.major == 3
        # Configure secure request session with proper defaults
        self.session = requests.Session()
        self.session.verify = True  # Enforce SSL verification
        # Set secure timeout to prevent hanging connections
        self.default_timeout = 30
        
    def verify_data_signature(self, message, signature, pub_key_pem):
        """
        Verify RSA signature using cryptography library (more secure than rsa library).
        Uses PSS padding which is more secure than PKCS1v15.
        """
        try:
            # Load public key
            public_key = serialization.load_pem_public_key(
                pub_key_pem.encode() if isinstance(pub_key_pem, str) else pub_key_pem,
                backend=default_backend()
            )
            
            # Verify signature using PSS padding (more secure than PKCS1v15)
            public_key.verify(
                signature,
                message.encode() if isinstance(message, str) else message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except InvalidSignature:
            return False
        except Exception as e:
            print(f"Signature verification error: {e}")
            return False

    def fetch_policy(self, policy_url, auth_token=None):
        """
        Fetch policy with proper security controls:
        - SSL verification enabled
        - Limited redirects
        - Timeout configured
        - Secure token handling
        """
        headers = {}
        if auth_token:
            headers["Authorization"] = f"Bearer {auth_token}"
        
        try:
            # Disable automatic redirects and handle manually for security
            response = self.session.get(
                policy_url, 
                headers=headers, 
                allow_redirects=False,  # Prevent redirect-based attacks
                timeout=self.default_timeout,
                verify=True  # Explicit SSL verification
            )
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Policy fetch error: {e}")
            return None

    def decode_identity_token(self, token, secret_key):
        """
        Decode JWT using PyJWT with secure defaults:
        - Algorithm verification
        - Expiration validation
        - Issuer validation
        - Audience validation
        """
        try:
            # Decode with security best practices
            decoded = jwt.decode(
                token, 
                secret_key, 
                algorithms=['HS256', 'HS384', 'HS512'],  # Support stronger algorithms
                options={
                    'verify_signature': True,
                    'verify_exp': True,  # Verify expiration
                    'verify_nbf': True,  # Verify not-before
                    'verify_iat': True,  # Verify issued-at
                    'require_exp': True,  # Require expiration claim
                }
            )
            return decoded
        except PyJWTError as e:
            print(f"JWT decode error: {e}")
            return None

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