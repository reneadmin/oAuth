import os
import requests
import base64
from flask import Flask, redirect, request, session, jsonify

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography import x509
from cryptography.hazmat.backends import default_backend

import base64

app = Flask(__name__)
app.secret_key = 'random_secret_key'  # Replace with a secure key in production

# Configuration
ACCOUNT         = 'Wp-xhZMGEWRIIgVjPwTC1aKJJ0VCRZ_4bScUVXof7e0'
CLIENT_ID       = 'f8df69b9ebd7b6646b75016519332167'
CLIENT_SECRET   = 'ed26e1c231a745650b6ef695a92e8b3c'
REDIRECT_URI    = 'http://localhost:5100/callback'
# AUTH_URL        = 'https://oauth-sandbox.rabobank.nl/openapi/sandbox/oauth2/authorize'
AUTH_URL        = 'https://oauth-sandbox.rabobank.nl/openapi/sandbox/oauth2-premium/authorize'
TOKEN_URL       = 'https://oauth-sandbox.rabobank.nl/openapi/sandbox/oauth2-premium/token'
API_URL         = f'https://api-sandbox.rabobank.nl/openapi/sandbox/payments/insight/accounts/{ACCOUNT}/transactions?bookingStatus=booked&dateFrom=2021-01-18T02:41:10.529Z&dateTo=2021-08-18T02:41:10.529Z'
SCOPE           = 'bai.accountinformation.read'
PEM_FILES       = {"RefreshToken":"lidl-kv-RaboApi-RefreshToken","Certificate":"lidl-kv-RaboApi-cert.pem", "Key":"lidl-kv-RaboApi-key.pem","KeyDecrypted":"lidl-kv-RaboApi-key.pem"} #TODO: Update Key file



class Credentials(object):
    def __init__(self, 
                 client_id,
                 client_secret,
                 pem_cert_file, 
                 pem_key_file,
                 pem_key_decrypted_file=None, 
                 pem_key_password=None,
                 refresh_token_file=None):

        self.client_id                  = client_id
        self.client_secret              = client_secret
        self.pem_key_decrypted_file     = pem_key_decrypted_file
        self.pem_cert_file              = pem_cert_file
        self.pem_key_file               = pem_key_file
        self.refresh_token_file         = refresh_token_file
        
        self.certificate_pem_string     =  self.get_certificate_pem_string()
        self.certificate_der_string     =  self.get_certificate_der_string()
        
        self.certificate_serialnumber   =  self.get_certificate_pem_serialnumber()

        self.private_key                =  self.get_private_key_pem()
        self.public_key                 =  self.get_public_key_pem()
        self.refresh_token              =  self.get_refresh_token()
            

    def get_private_key_pem(self):
        #Load the private key from key.pem
        with open(self.pem_key_file, "rb") as key_file:
            private_key = serialization.load_pem_private_key(
                key_file.read(),
                
                #TODO
                password=None
                #password=b"Ilionx!001"  # Use password=b"yourpassword" if key is encrypted 
                #password=self.pem_key_password.encode('utf-8') if self.pem_key_password else None
                #TODO: REMOVE THIS PASSWORD FROM THE CODE, IT IS NOT SAFE TO STORE IT HERE!
                
            )
        return private_key

    
    def get_public_key_pem(self):
                
        with open(self.pem_cert_file, "rb") as f:
            cert_data = f.read()

        certificate = x509.load_pem_x509_certificate(cert_data, default_backend())


        # Extract the public key
        public_key = certificate.public_key()

            
        return public_key
    
    def get_certificate_pem_string(self):

        # Load the certificate and extract the public key
        with open(self.pem_cert_file, "rb") as cert_file:
            certificate_pem_bytes    = cert_file.read()
            certificate_pem_verify   = x509.load_pem_x509_certificate(certificate_pem_bytes)
            certificate_pem          = x509.load_pem_x509_certificate(certificate_pem_bytes, default_backend())
            certificate_pem_string   = certificate_pem.public_bytes(encoding=serialization.Encoding.PEM).decode('utf-8')
            
            
            public_key_verify       = certificate_pem_verify.public_key() # TODO: Use this public key to verify the signature
                        
            
        return certificate_pem_string

    def get_certificate_der_string(self):
        # Load certificate (PEM bytes from file or string)
        with open(self.pem_cert_file, "rb") as f:
            cert = x509.load_pem_x509_certificate(f.read())

        # Convert to DER format
        cert_der = cert.public_bytes(encoding=serialization.Encoding.DER)

        # Base64 encode it
        cert_b64 = base64.b64encode(cert_der).decode("ascii")
        return cert_b64

    def get_certificate_pem_serialnumber(self):
        # Load the certificate and extract the serial number
        with open(self.pem_cert_file, "rb") as cert_file:
            cert = x509.load_pem_x509_certificate(cert_file.read())
            print(cert.serial_number, 'Expected Value: 624583834518426863953369589407442566406719103362')
            return cert.serial_number


    def get_refresh_token(self):

        with open(self.refresh_token_file, "r") as refresh_token_file:
            refresh_token = refresh_token_file.read()
            print(f"RefreshToken: {refresh_token}")
            return refresh_token

credentials = Credentials(
    client_id               = CLIENT_ID,
    client_secret           = CLIENT_SECRET,
    pem_cert_file           = PEM_FILES["Certificate"],
    pem_key_file            = PEM_FILES["Key"],
    pem_key_decrypted_file  = PEM_FILES["KeyDecrypted"],
    refresh_token_file      = PEM_FILES["RefreshToken"]
    
    )



@app.route('/')
def home():
    # Step 1: Redirect user to authorization page
    authorization_uri = (f'{AUTH_URL}?response_type=code&client_id={CLIENT_ID}'
                         f'&redirect_uri={REDIRECT_URI}&scope={SCOPE}')
    return redirect(authorization_uri)

@app.route('/callback')
def callback():
    # Step 2: Receive code from redirect
    AUTHORIZATION_CODE = request.args.get('code')
    if not AUTHORIZATION_CODE:
        return "Authorization failed", 400

    # Step 3: Exchange code for access token    
    string = credentials.client_id + ":" + credentials.client_secret
    authorisation_base64 = base64.b64encode(string.encode())
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',

        'Authorization': f'Basic {authorisation_base64.decode()}',
    }


    data = {
        'grant_type': 'authorization_code',
        'code': AUTHORIZATION_CODE,
        'redirect_uri': REDIRECT_URI
    }

    token_response = requests.post(TOKEN_URL, headers=headers, data=data)
    if token_response.status_code != 200:
        return f"Failed to get access token: {token_response.status_code} ({token_response.text}), Authorisation: {authorisation_base64.decode()}", 400

    token_json              = token_response.json()
    access_token            = token_json['access_token']
    
    

    print(f"Authorisation Code: \n {AUTHORIZATION_CODE} \n\n")
    refresh_token          = token_json.get('refresh_token', None)
    
    print(f"Access Token: \n {access_token} \n\n")
    refresh_token          = token_json.get('refresh_token', None)
    
    print(f"Refresh Token: \n {refresh_token} \n\n")
    session['access_token'] = access_token

    return redirect('/transactions')

@app.route('/transactions')
def transactions():
    access_token = session.get('access_token')
    #print(f"Access Token: {access_token}")
    if not access_token:
        return "Access token not found", 403

    # Generate Digest and Signature
    #---------------------------------------
    

    digest          = generate_digest(body=b"")  # Empty body for this api
    serialnumber    = credentials.certificate_serialnumber
    date            = "Thu, 18 Mar 2021 15:10:46 GMT"
    x_request_id    = "e9c96b7e-8470-410a-937c-396fe9512fea"  # Example UUID, should be unique for each request
    signature       = generate_signature(digest=digest, date=date, x_request_id=x_request_id)  

    
    # Step 5: Call API using token, digest and signature
    #--------------------------------------------------------------
    # The api call should contain the headers as given below.
    # - X-IBM-Client-Id             : this is the client id, which is the id of the application registered in the Rabobank API portal. 
    # - Authorization               : this is the access token received in the previous step.
    # - TPP-Signature-Certificate   : This is the certificate of the Rabobank API portal (aka public key) that is used to sign the request.
    # - Signature-Certificate       : Same as TPP-Signature-Certificate
    # - X-Request-ID                : This is a unique identifier for the request, generated by the client application (this app)
    # - Digest                      : This is a hash of the request body, which is used to verify the integrity of the request. The body is empty in this case, so the hash is calculated on an empty string.
    # - Signature
    
    
    headers = {
        "X-IBM-Client-Id"           : f"{CLIENT_ID}",
        "Authorization"             : f"Bearer {access_token}",
    #   "Authorization"             : "Bearer AAIgZjhkZjY5YjllYmQ3YjY2NDZiNzUwMTY1MTkzMzIxNjea-0oC3PsInqF1rZe_MSzO3Yh4QcdLKDKl274Vn5fAHTQaU88SUAGCsc6q1jVC28mZfIK3EHuqRoQB-uyutYu_xnNYcZQhrQA71KDvzo1RNZgEmQrpngu9dBz6MTfWrrzR4QxCjrK-L2-i8cv5yz3eUSLrr8OFZyih1WENjV-EfJz-3EJiGBFcLy-QLQ6vS7KFVxp39btcpSx4_sQyYARfwP4kt6NfoN2rpNQx4lAVUw",
        # "TPP-Signature-Certificate" : "MIIDRjCCAi6gAwIBAgIQXLhIOWv/QDilWReE4m7LBDANBgkqhkiG9w0BAQsFADAgMR4wHAYDVQQDExVkZXZlbG9wZXIucmFib2JhbmsubmwwHhcNMjUwODE0MDgzMTAzWhcNMjYwODE0MDg0MTAzWjAgMR4wHAYDVQQDExVkZXZlbG9wZXIucmFib2JhbmsubmwwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEKAoIBAQDZCv4BSAEXdf5pfTJQvr1lNY0IIILgM5wPGhRXo+ycJokN+BADPG+yqJqh8Prb9hNU47ipWW8HJ80N5syL6jHIM30WsGaRVDZjlOO+gkqCc184G79d7uYGEiNhsb8n7qkGQw5qSpKdlskjyPszV6KUpYWZXnnakGJRcVmFbxs9GkmOxRbk9m+IKUdy4A8Qbi9StVxTM4y8WYu+OorZTv58sqar6AATR+qEtwu759vPdIHRuL0+1gzHITJ98Rr+oYqDocloJv41iwW+tRxq1+aDUaQGFi/J/cT02Cx4Jh00CjK5B0QQ/ymiQMZSv49rqMc1eAbg1DZg3Y221ogvfEMxAgMBAAGjfDB6MA4GA1UdDwEB/wQEAwIFoDAJBgNVHRMEAjAAMB0GA1UdJQQWMBQGCCsGAQUFBwMBBggrBgEFBQcDAjAfBgNVHSMEGDAWgBRUo8w5zjdbmmtOSRCTxZuoa5dgKDAdBgNVHQ4EFgQUVKPMOc43W5prTkkQk8WbqGuXYCgwDQYJKoZIhvcNAQELBQADggEBAMdRaO9KYP/21VXOwJHrEiAmedX5a5Yw/9PE16OaMC8nBy/ZoGAZY0iz56ITUPcsi/KHANvMoXF3WMvLQFv7jY8JWnSDzUCR01glqRyRniIkFUALgpy2gYy7MqPOXcGNXituXeMVF917OR80PRyjejXkXwgcTvgqSlgn4sPSohoRWqf4OyoJUUsj6nb9sgekuLCsWZkW1whP9S5wGdUQYIOifElIt3JGX3cyBchmaVm3p1ecUC2JtWc2Kq96WfIG812wEEPISRyh07KEDbAePcAefSk4o4dGkPPpbWRe8GAlsfWpBIp5WXSVwj2E2rZTRsAmbeoHMVUTwH3fiS6V0yU=",#credentials.certificate_pem_string,   #"MIIDkDCCAnigAwIBAgIEWs3AJDANBgkqhkiG9w0BAQsFADCBiTELMAkGA1UEBhMCTkwxEDAOBgNVBAgMB1V0cmVjaHQxEDAOBgNVBAcMB1V0cmVjaHQxETAPBgNVBAoMCFJhYm9iYW5rMRwwGgYDVQQLDBNPbmxpbmUgVHJhbnNhY3Rpb25zMSUwIwYDVQQDDBxQU0QyIEFQSSBQSSBTZXJ2aWNlcyBTYW5kYm94MB4XDTE4MDQxMTA3NTgyOFoXDTIzMDQxMTA3NTgyOFowgYkxCzAJBgNVBAYTAk5MMRAwDgYDVQQIDAdVdHJlY2h0MRAwDgYDVQQHDAdVdHJlY2h0MREwDwYDVQQKDAhSYWJvYmFuazEcMBoGA1UECwwTT25saW5lIFRyYW5zYWN0aW9uczElMCMGA1UEAwwcUFNEMiBBUEkgUEkgU2VydmljZXMgU2FuZGJveDCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBANoAjqGWUgCIm2F+0sBSEwLal+T3u+uldLikpxHCB8iL1GD7FrRjcA+MVsxhvHly7vRsHK+tQyMSaeK782RHpY33qxPLc8LmoQLb2EuiQxXj9POYkYBQ74qkrZnvKVlR3WoyQWeDOXnSY2wbNFfkP8ET4ElwyuIIEriwYhab0OIrnnrO8X82/SPZxHwEd3aQjQ6uhiw8paDspJbS5WjEfuwY16KVVUYlhbtAwGjvc6aK0NBm+LH9fMLpAE6gfGZNy0gzMDorVNbkQK1IoAGD8p9ZHdB0F3FwkILEjUiQW6nK+/fKDNJ0TBbpgZUpY8bR460qzxKdeZ1yPDqX2Cjh6fkCAwEAATANBgkqhkiG9w0BAQsFAAOCAQEAYL4iD6noMJAt63kDED4RB2mII/lssvHhcxuDpOm3Ims9urubFWEpvV5TgIBAxy9PBinOdjhO1kGJJnYi7F1jv1qnZwTV1JhYbvxv3+vk0jaiu7Ew7G3ASlzruXyMhN6t6jk9MpaWGl5Uw1T+gNRUcWQRR44g3ahQRIS/UHkaV+vcpOa8j186/1X0ULHfbcVQk4LMmJeXqNs8sBAUdKU/c6ssvj8jfJ4SfrurcBhY5UBTOdQOXTPY85aU3iFloerx7Oi9EHewxInOrU5XzqqTz2AQPXezexVeAQxP27lzqCmYC7CFiam6QBr06VebkmnPLfs76n8CDc1cwE6gUl0rMA==",#credentials.certificate_der_string,#"MIIDkDCCAnigAwIBAgIEWs3AJDANBgkqhkiG9w0BAQsFADCBiTELMAkGA1UEBhMCTkwxEDAOBgNVBAgMB1V0cmVjaHQxEDAOBgNVBAcMB1V0cmVjaHQxETAPBgNVBAoMCFJhYm9iYW5rMRwwGgYDVQQLDBNPbmxpbmUgVHJhbnNhY3Rpb25zMSUwIwYDVQQDDBxQU0QyIEFQSSBQSSBTZXJ2aWNlcyBTYW5kYm94MB4XDTE4MDQxMTA3NTgyOFoXDTIzMDQxMTA3NTgyOFowgYkxCzAJBgNVBAYTAk5MMRAwDgYDVQQIDAdVdHJlY2h0MRAwDgYDVQQHDAdVdHJlY2h0MREwDwYDVQQKDAhSYWJvYmFuazEcMBoGA1UECwwTT25saW5lIFRyYW5zYWN0aW9uczElMCMGA1UEAwwcUFNEMiBBUEkgUEkgU2VydmljZXMgU2FuZGJveDCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBANoAjqGWUgCIm2F+0sBSEwLal+T3u+uldLikpxHCB8iL1GD7FrRjcA+MVsxhvHly7vRsHK+tQyMSaeK782RHpY33qxPLc8LmoQLb2EuiQxXj9POYkYBQ74qkrZnvKVlR3WoyQWeDOXnSY2wbNFfkP8ET4ElwyuIIEriwYhab0OIrnnrO8X82/SPZxHwEd3aQjQ6uhiw8paDspJbS5WjEfuwY16KVVUYlhbtAwGjvc6aK0NBm+LH9fMLpAE6gfGZNy0gzMDorVNbkQK1IoAGD8p9ZHdB0F3FwkILEjUiQW6nK+/fKDNJ0TBbpgZUpY8bR460qzxKdeZ1yPDqX2Cjh6fkCAwEAATANBgkqhkiG9w0BAQsFAAOCAQEAYL4iD6noMJAt63kDED4RB2mII/lssvHhcxuDpOm3Ims9urubFWEpvV5TgIBAxy9PBinOdjhO1kGJJnYi7F1jv1qnZwTV1JhYbvxv3+vk0jaiu7Ew7G3ASlzruXyMhN6t6jk9MpaWGl5Uw1T+gNRUcWQRR44g3ahQRIS/UHkaV+vcpOa8j186/1X0ULHfbcVQk4LMmJeXqNs8sBAUdKU/c6ssvj8jfJ4SfrurcBhY5UBTOdQOXTPY85aU3iFloerx7Oi9EHewxInOrU5XzqqTz2AQPXezexVeAQxP27lzqCmYC7CFiam6QBr06VebkmnPLfs76n8CDc1cwE6gUl0rMA==",
        "Signature-Certificate"     : "MIIDRjCCAi6gAwIBAgIQXLhIOWv/QDilWReE4m7LBDANBgkqhkiG9w0BAQsFADAgMR4wHAYDVQQDExVkZXZlbG9wZXIucmFib2JhbmsubmwwHhcNMjUwODE0MDgzMTAzWhcNMjYwODE0MDg0MTAzWjAgMR4wHAYDVQQDExVkZXZlbG9wZXIucmFib2JhbmsubmwwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEKAoIBAQDZCv4BSAEXdf5pfTJQvr1lNY0IIILgM5wPGhRXo+ycJokN+BADPG+yqJqh8Prb9hNU47ipWW8HJ80N5syL6jHIM30WsGaRVDZjlOO+gkqCc184G79d7uYGEiNhsb8n7qkGQw5qSpKdlskjyPszV6KUpYWZXnnakGJRcVmFbxs9GkmOxRbk9m+IKUdy4A8Qbi9StVxTM4y8WYu+OorZTv58sqar6AATR+qEtwu759vPdIHRuL0+1gzHITJ98Rr+oYqDocloJv41iwW+tRxq1+aDUaQGFi/J/cT02Cx4Jh00CjK5B0QQ/ymiQMZSv49rqMc1eAbg1DZg3Y221ogvfEMxAgMBAAGjfDB6MA4GA1UdDwEB/wQEAwIFoDAJBgNVHRMEAjAAMB0GA1UdJQQWMBQGCCsGAQUFBwMBBggrBgEFBQcDAjAfBgNVHSMEGDAWgBRUo8w5zjdbmmtOSRCTxZuoa5dgKDAdBgNVHQ4EFgQUVKPMOc43W5prTkkQk8WbqGuXYCgwDQYJKoZIhvcNAQELBQADggEBAMdRaO9KYP/21VXOwJHrEiAmedX5a5Yw/9PE16OaMC8nBy/ZoGAZY0iz56ITUPcsi/KHANvMoXF3WMvLQFv7jY8JWnSDzUCR01glqRyRniIkFUALgpy2gYy7MqPOXcGNXituXeMVF917OR80PRyjejXkXwgcTvgqSlgn4sPSohoRWqf4OyoJUUsj6nb9sgekuLCsWZkW1whP9S5wGdUQYIOifElIt3JGX3cyBchmaVm3p1ecUC2JtWc2Kq96WfIG812wEEPISRyh07KEDbAePcAefSk4o4dGkPPpbWRe8GAlsfWpBIp5WXSVwj2E2rZTRsAmbeoHMVUTwH3fiS6V0yU=",#credentials.certificate_pem_string,   #"MIIDkDCCAnigAwIBAgIEWs3AJDANBgkqhkiG9w0BAQsFADCBiTELMAkGA1UEBhMCTkwxEDAOBgNVBAgMB1V0cmVjaHQxEDAOBgNVBAcMB1V0cmVjaHQxETAPBgNVBAoMCFJhYm9iYW5rMRwwGgYDVQQLDBNPbmxpbmUgVHJhbnNhY3Rpb25zMSUwIwYDVQQDDBxQU0QyIEFQSSBQSSBTZXJ2aWNlcyBTYW5kYm94MB4XDTE4MDQxMTA3NTgyOFoXDTIzMDQxMTA3NTgyOFowgYkxCzAJBgNVBAYTAk5MMRAwDgYDVQQIDAdVdHJlY2h0MRAwDgYDVQQHDAdVdHJlY2h0MREwDwYDVQQKDAhSYWJvYmFuazEcMBoGA1UECwwTT25saW5lIFRyYW5zYWN0aW9uczElMCMGA1UEAwwcUFNEMiBBUEkgUEkgU2VydmljZXMgU2FuZGJveDCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBANoAjqGWUgCIm2F+0sBSEwLal+T3u+uldLikpxHCB8iL1GD7FrRjcA+MVsxhvHly7vRsHK+tQyMSaeK782RHpY33qxPLc8LmoQLb2EuiQxXj9POYkYBQ74qkrZnvKVlR3WoyQWeDOXnSY2wbNFfkP8ET4ElwyuIIEriwYhab0OIrnnrO8X82/SPZxHwEd3aQjQ6uhiw8paDspJbS5WjEfuwY16KVVUYlhbtAwGjvc6aK0NBm+LH9fMLpAE6gfGZNy0gzMDorVNbkQK1IoAGD8p9ZHdB0F3FwkILEjUiQW6nK+/fKDNJ0TBbpgZUpY8bR460qzxKdeZ1yPDqX2Cjh6fkCAwEAATANBgkqhkiG9w0BAQsFAAOCAQEAYL4iD6noMJAt63kDED4RB2mII/lssvHhcxuDpOm3Ims9urubFWEpvV5TgIBAxy9PBinOdjhO1kGJJnYi7F1jv1qnZwTV1JhYbvxv3+vk0jaiu7Ew7G3ASlzruXyMhN6t6jk9MpaWGl5Uw1T+gNRUcWQRR44g3ahQRIS/UHkaV+vcpOa8j186/1X0ULHfbcVQk4LMmJeXqNs8sBAUdKU/c6ssvj8jfJ4SfrurcBhY5UBTOdQOXTPY85aU3iFloerx7Oi9EHewxInOrU5XzqqTz2AQPXezexVeAQxP27lzqCmYC7CFiam6QBr06VebkmnPLfs76n8CDc1cwE6gUl0rMA==",
        "PSU-IP-Address"            : "",
        "X-Request-ID"              : x_request_id,#TODO: Generate a unique ID for each request
        "Digest"                    : digest, #"sha-512=z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg==",
        "Signature"                 : f"keyId='{serialnumber}',algorithm='rsa-sha512',headers='date digest x-request-id',signature='{signature}'",#ckfJsOBu3DRPVQzqIpwte8tUMxg6Mb6ThuA7hH3LuvZtjr8DS4OIKCRPTuC0IgyoCsUciD4CIa2hOWTZHf5tdQsXpruyem7GldFUA2zQFErC9wtAFxGSRs4f+sIKiX5knY//snxlq7xrZVtLc/jqBOBvy/X771SE2GIjtODVO3dcjXR5lnFIc+7uQBSXji9q13JhdJrkNJQt+XlbE0Z5FDTWsu1ZfLa+5Ky7S7+RGANyI02nCekHYc3Un8qdv3g46zw1TubL+HtZyao9mUor576jGiI/gBu9in/IXbZ7typ9kaAmN9iNR1Cw/9sbPJUtydTt1TWn0JWifPtr/+FjBQ==\"",
        "Date"                      : date,
        "accept"                    : "application/json"
    }

    print("📦 Headers:\n", headers)
    response = requests.get(API_URL, headers=headers, cert=(PEM_FILES["Certificate"], PEM_FILES["Key"]))
    if response.status_code != 200:
        return f"API call failed: {response.text}", 400

    return jsonify(response.json())

def generate_digest(body=b""):
 
    # WORKING VERSION: digest          = base64.b64encode(hashes.Hash(hashes.SHA512()).finalize()).decode() 
    # Empty body results in: sha-512=z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg==
    
    digest = hashes.Hash(hashes.SHA512())
    digest.update(body)  # body must be of type bytes
    digest_final = digest.finalize()
    encoded_digest = f"sha-512={base64.b64encode(digest_final).decode()}"
    print("📦 Digest (Base64):\n", encoded_digest)
    return encoded_digest  # Returns the digest in the format sha-512=base64_encoded_value
  
def generate_signature(digest, date, x_request_id):
        

    signing_string_dict={
        "digest"                    :"sha-512=z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg==",
        "date"                      :"Thu, 18 Mar 2021 15:10:46 GMT",
        "x-request-id"              :"e9c96b7e-8470-410a-937c-396fe9512fea"
    }


    signing_string=f"""date: {signing_string_dict['date']}\ndigest: {signing_string_dict['digest']}\nx-request-id: {signing_string_dict['x-request-id']}"""
    print(f"📦 Signing String:\n{repr(signing_string)}")
    signing_string_binary = signing_string.encode('utf-8')

    # Sign the message with SHA512
    signature = credentials.private_key.sign(
        signing_string_binary,
        padding.PKCS1v15(),
        hashes.SHA512()
    )

    # Encode the signature in Base64
    signature_b64 = base64.b64encode(signature).decode()
    print("📦 Signature (Base64):\n", signature_b64)

    # Verify the signature
    try:
        credentials.public_key.verify(
            base64.b64decode(signature_b64),
            signing_string_binary,
            padding.PKCS1v15(),
            hashes.SHA512()
        )
        print("✅ Signature verified successfully.")
    except Exception as e:
        print("❌ Signature verification failed:", str(e))
        
        
    return signature_b64  # Returns the signature in Base64 format

@app.route('/refresh_token')
def refresh_token():
    REFRESH_TOKEN = credentials.refresh_token

    # Get access token    
    string = credentials.client_id + ":" + credentials.client_secret
    authorisation_base64 = base64.b64encode(string.encode())
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',

        'Authorization': f'Basic {authorisation_base64.decode()}',
    }


    data = {
        
        # 'code': REFRESH_TOKEN,
        'redirect_uri': REDIRECT_URI,
        'grant_type': 'authorization_code',
        # 'refresh_token': REFRESH_TOKEN,
        'redirect_uri': REDIRECT_URI
    }

    token_response = requests.post(TOKEN_URL, headers=headers, data=data)
    if token_response.status_code != 200:
        return f"Failed to get access token: {token_response.status_code} ({token_response.text}), Authorisation: {authorisation_base64.decode()}", 400

    token_json              = token_response.json()
    access_token            = token_json['access_token']
    print(f"Access Token: \n {access_token} \n\n")
    refresh_token          = token_json.get('refresh_token', None)
    print(f"Refresh Token: \n {refresh_token} \n\n")
    session['access_token'] = access_token

    return redirect('/transactions')


if __name__ == '__main__':
    app.run(debug=True, port=5100)


