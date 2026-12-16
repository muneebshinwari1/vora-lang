"""Interactive OIDC public client for a trusted local approval executor."""
import secrets
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

import jwt
import requests
from authlib.integrations.requests_client import OAuth2Session


def https(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.fragment or parts.query:
        raise ValueError("Expected a trusted HTTPS endpoint")
    return url


def document(url):
    response = requests.get(https(url), timeout=10, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError("OIDC metadata unavailable")
    return response.json()


def identify(token, jwks, config, nonce):
    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    keys = [k for k in jwks["keys"] if k.get("kid") == kid and k.get("kty") == "RSA"
            and k.get("use", "sig") == "sig" and k.get("alg", "RS256") == "RS256"]
    if not kid or len(keys) != 1:
        raise ValueError("Unrecognized signing key")
    client = config["client_id"]
    claims = jwt.decode(token, jwt.PyJWK.from_dict(keys[0]).key, algorithms=["RS256"],
                        issuer=config["issuer"], audience=client,
                        options={"require": ["iss", "aud", "exp", "iat", "sub", "nonce"]})
    if (claims["iss"] != config["issuer"] or claims["aud"] not in (client, [client])
            or claims.get("azp", client) != client or claims["nonce"] != nonce
            or not isinstance(claims["sub"], str) or not claims["sub"]
            or claims["sub"] not in config["subjects"]):
        raise ValueError("Unauthorized operator")
    return claims["sub"]


def callback(path, state):
    parts = urlsplit(path)
    query = parse_qs(parts.query, keep_blank_values=True)
    if (parts.path != "/callback" or query.get("state") != [state] or "error" in query
            or len(query.get("code", [])) != 1 or not query["code"][0]):
        raise ValueError("Invalid login response")
    return query["code"][0]


def login(config):
    issuer = https(config["issuer"])
    if not isinstance(config["subjects"], list) or not config["subjects"] or not config["client_id"]:
        raise ValueError("Missing subject allowlist or client ID")
    metadata = document(issuer.rstrip("/") + "/.well-known/openid-configuration")
    if metadata["issuer"] != issuer:
        raise ValueError("Issuer mismatch")
    verifier = secrets.token_urlsafe(48)
    nonce = secrets.token_urlsafe(32)
    state = secrets.token_urlsafe(32)
    redirect = "http://127.0.0.1:18642/callback"
    client = OAuth2Session(config["client_id"], scope="openid", redirect_uri=redirect,
                           token_endpoint_auth_method="none", code_challenge_method="S256")
    url, _ = client.create_authorization_url(https(metadata["authorization_endpoint"]),
                                             state=state, nonce=nonce, code_verifier=verifier)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            try:
                if self.headers.get("Host") != "127.0.0.1:18642":
                    raise ValueError()
                self.server.code = callback(self.path, state)
            except ValueError:
                self.send_error(400)
                return
            self.send_response(200)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"Return to the Vora terminal to check the result.")

    with HTTPServer(("127.0.0.1", 18642), Handler) as server:
        server.timeout = 120
        server.code = None
        Handler.timeout = 5
        if not webbrowser.open(url):
            raise ValueError("Browser unavailable")
        server.handle_request()
        if not server.code:
            raise ValueError("Login cancelled or timed out")
    token = client.fetch_token(https(metadata["token_endpoint"]), code=server.code,
                               grant_type="authorization_code", code_verifier=verifier,
                               timeout=15, allow_redirects=False)
    return identify(token["id_token"], document(metadata["jwks_uri"]), config, nonce)
