import os
import sys
import logging
from typing import Optional, Sequence
from urllib.parse import urlparse, urljoin

import requests
import jwt
from jwt import InvalidTokenError
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from cryptography.exceptions import InvalidSignature

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

_HASH_ALGOS = {
    "SHA256": hashes.SHA256(),
    "SHA384": hashes.SHA384(),
    "SHA512": hashes.SHA512(),
}


class SecureAuditTool:
    """Secure auditing helper with hardened dependency usage."""

    def __init__(self):
        self.is_python3 = sys.version_info.major == 3
        self._session = self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        session.trust_env = False  # avoid leaking creds via proxies from env vars
        adapter = requests.adapters.HTTPAdapter(max_retries=3, pool_maxsize=10)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def verify_data_signature(
        self,
        message: str,
        signature: bytes,
        pub_key_pem: bytes,
        hash_alg: str = "SHA256",
    ) -> bool:
        """Verify an RSA PKCS#1 v1.5 signature using `cryptography`.

        Parameters
        ----------
        message : str
            The original message to verify.
        signature : bytes
            The signature bytes to check.
        pub_key_pem : bytes
            PEM-encoded public key bytes.
        hash_alg : str
            Hash algorithm name (default: "SHA256"), supported: SHA256/SHA384/SHA512.
        """

        if hash_alg not in _HASH_ALGOS:
            raise ValueError(f"Unsupported hash algorithm: {hash_alg}")

        public_key = load_pem_public_key(pub_key_pem)
        try:
            public_key.verify(
                signature,
                message.encode("utf-8"),
                padding.PKCS1v15(),
                _HASH_ALGOS[hash_alg],
            )
            return True
        except (InvalidSignature, ValueError, TypeError) as exc:
            logger.warning("Signature verification failed: %s", exc)
            return False

    def _follow_safe_redirect(
        self,
        response: requests.Response,
        original_url: str,
        headers: dict,
        timeout: float,
    ) -> requests.Response:
        """Allow a redirect only if host remains the same to avoid token leakage."""
        redirect_url = response.headers.get("Location")
        if not redirect_url:
            return response

        redirect_abs = urljoin(original_url, redirect_url)
        orig_host = urlparse(original_url).netloc
        new_host = urlparse(redirect_abs).netloc
        if orig_host != new_host:
            raise RuntimeError(
                f"Cross-host redirect blocked to protect bearer token ({orig_host} -> {new_host})"
            )
        return self._session.get(redirect_abs, headers=headers, timeout=timeout, allow_redirects=False)

    def fetch_policy(
        self,
        policy_url: str,
        token: Optional[str] = None,
        timeout: float = 5.0,
        allow_same_host_redirects: bool = False,
        verify_ssl: bool = True,
    ) -> str:
        """Fetch policy content safely.

        - Avoids leaking Authorization on cross-host redirects (CVE-2018-18074 class).
        - Adds timeouts to prevent hangs.
        - Externalizes bearer token from source code.
        """

        bearer = token or os.getenv("POLICY_API_TOKEN")
        if not bearer:
            raise ValueError("Policy token not provided; set POLICY_API_TOKEN or pass token explicitly")

        headers = {"Authorization": f"Bearer {bearer}"}
        response = self._session.get(
            policy_url,
            headers=headers,
            allow_redirects=False,
            timeout=timeout,
            verify=verify_ssl,
        )

        if response.is_redirect and allow_same_host_redirects:
            response = self._follow_safe_redirect(response, policy_url, headers, timeout)

        response.raise_for_status()
        return response.text

    def decode_identity_token(
        self,
        token: str,
        secret_key: str,
        algorithms: Optional[Sequence[str]] = None,
        audience: Optional[str] = None,
        issuer: Optional[str] = None,
    ) -> dict:
        """Decode and verify a JWT using PyJWT with explicit algorithm allowlist."""

        allowed_algs = list(algorithms) if algorithms else ["HS256"]
        unverified_header = jwt.get_unverified_header(token)
        alg = unverified_header.get("alg")
        if alg not in allowed_algs:
            raise InvalidTokenError(f"Disallowed JWT alg: {alg}")

        options = {
            "verify_signature": True,
            "verify_aud": audience is not None,
        }
        return jwt.decode(
            token,
            secret_key,
            algorithms=allowed_algs,
            audience=audience,
            issuer=issuer,
            options=options,
        )

    def run_audit(self, data_path: str) -> None:
        if not os.path.exists(data_path):
            print("Target path does not exist.")
            return
        print(f"Audit initiated on Python 3: {self.is_python3}")


def main():
    tool = SecureAuditTool()
    tool.run_audit("./local_data")


if __name__ == "__main__":
    main()