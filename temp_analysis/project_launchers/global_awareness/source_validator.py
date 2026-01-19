
import ssl
import socket
from urllib.parse import urlparse

def verify_tls_certificate(url):
    try:
        parsed = urlparse(url)
        hostname = parsed.netloc
        context = ssl.create_default_context()
        with socket.create_connection((hostname, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                # Basic check: valid notBefore/notAfter
                return True, cert
    except Exception as e:
        return False, str(e)

def is_source_trusted(source_entry, trusted_list):
    # stub: compare name or URL in trusted_list, could include signature verification
    for t in trusted_list:
        if source_entry.get("name") == t.get("name") and source_entry.get("url")==t.get("url"):
            return True
    return False
