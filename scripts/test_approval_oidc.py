"""Synthetic OIDC checks with real RSA signatures and a loopback browser callback."""
import json
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import jwt
import requests
from cryptography.hazmat.primitives.asymmetric import rsa

import approval_oidc as oidc


class LoginTests(unittest.TestCase):
    def setUp(self):
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
        self.keys = {"keys": [dict(public, kid="one")]}
        self.config = dict(issuer="https://id.example", client_id="vora", subjects=["alice"])
        self.claims = dict(iss=self.config["issuer"], aud="vora", sub="alice", nonce="test",
                           iat=int(time.time()), exp=int(time.time())+60)

    def token(self, **changes):
        return jwt.encode({**self.claims, **changes}, self.key, algorithm="RS256", headers={"kid":"one"})

    def test_identity(self):
        def check(token):
            return oidc.identify(token, self.keys, self.config, "test")
        self.assertEqual(check(self.token()), "alice")
        for change in [dict(iss="https://other.example"), dict(aud="someone"), dict(sub="bob"),
                       dict(exp=1), dict(nonce="wrong"), dict(azp="wrong"), dict(aud=["vora","other"])]:
            with self.assertRaises((ValueError, jwt.InvalidTokenError)):
                check(self.token(**change))
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        with self.assertRaises(jwt.InvalidSignatureError):
            check(self.token())

    def test_callback(self):
        for path in ["/wrong?state=s&code=c", "/callback?state=x&code=c",
                     "/callback?state=s&code=c&code=d", "/callback?state=s&error=denied"]:
            with self.assertRaises(ValueError):
                oidc.callback(path, "s")

    def test_browser(self):
        issuer = self.config["issuer"]
        metadata = dict(issuer=issuer, authorization_endpoint=issuer+"/auth",
                        token_endpoint=issuer+"/token", jwks_uri=issuer+"/keys")
        params = {}

        def browser(url):
            params.update(parse_qs(urlsplit(url).query))
            threading.Thread(target=requests.get, args=(params["redirect_uri"][0],),
                             kwargs=dict(params=dict(state=params["state"][0], code="abc"), timeout=5)).start()
            return True

        def exchange(session, request, **kwargs):
            from hashlib import sha256
            from base64 import urlsafe_b64encode
            self.assertEqual(request.url, issuer + "/token")
            fields = parse_qs(request.body)
            self.assertEqual(fields["code"], ["abc"])
            self.assertEqual(fields["client_id"], ["vora"])
            self.assertEqual(fields["redirect_uri"], params["redirect_uri"])
            digest = sha256(fields["code_verifier"][0].encode()).digest()
            self.assertEqual(params["code_challenge"], [urlsafe_b64encode(digest).decode().rstrip("=")])
            response = requests.Response()
            response.status_code = 200
            response._content = json.dumps(dict(id_token=self.token(nonce=params["nonce"][0]),
                                                access_token="fixture", token_type="Bearer")).encode()
            return response

        with patch.object(oidc, "document", side_effect=[metadata, self.keys]), \
             patch.object(oidc.webbrowser, "open", browser), \
             patch.object(oidc.OAuth2Session, "send", exchange):
            self.assertEqual(oidc.login(self.config), "alice")


if __name__ == "__main__":
    unittest.main()
