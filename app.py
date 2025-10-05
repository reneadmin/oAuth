# Examples:
# https://developer.rabobank.nl/signing-apis-using-get-bulk-and-single
# https://developer.rabobank.nl/product/14414/api/14411#/BusinessAccountInsightTransactions_1214/operation/%2Faccounts%2F{account-id}%2Ftransactions/get

SCENARIO = "SANDBOX_WITH_OWN_CERTIFICATE"# "SANDBOX_WITH_EXAMPLE_CERTIFICATE" 
EXAMPLE_VALUES = [{"Date":"Tue, 15 Nov 2020 08:12:31 GMT", "X-Request-ID":"594d27d0-26d7-47dc-9d62-c307616220b6",
                  "Expected Signature":"""keyId="1523433508",algorithm="rsa-sha512",headers="date digest x-request-id",signature="ckfJsOBu3DRPVQzqIpwte8tUMxg6Mb6ThuA7hH3LuvZtjr8DS4OIKCRPTuC0IgyoCsUciD4CIa2hOWTZHf5tdQsXpruyem7GldFUA2zQFErC9wtAFxGSRs4f+sIKiX5knY//snxlq7xrZVtLc/jqBOBvy/X771SE2GIjtODVO3dcjXR5lnFIc+7uQBSXji9q13JhdJrkNJQt+XlbE0Z5FDTWsu1ZfLa+5Ky7S7+RGANyI02nCekHYc3Un8qdv3g46zw1TubL+HtZyao9mUor576jGiI/gBu9in/IXbZ7typ9kaAmN9iNR1Cw/9sbPJUtydTt1TWn0JWifPtr/+FjBQ==" """},
                  {"Date":"Thu, 18 Mar 2021 15:10:46 GMT", "X-Request-ID":"e9c96b7e-8470-410a-937c-396fe9512fea",
                   "Expected Signature": """keyId="1523433508",algorithm="rsa-sha512",headers="date digest x-request-id",signature="aS6D/cKMgEnAES6yVpKs2AjkxbPReF760F8hDHXLZ2ic0OFI84eIjRl2DYLJc4EPjNcsYvxaSyPypJvMnOiU3gnj4vrs/PrR5A/x2COA9fe6OwJThfLTPxeXoRxxw6sGEjRCrF06sY/IKmRPdp4AjVzYfBeAeshjzr/icghp/Zzi4DOOBp+39bdWUJDCVHM9m0V/LRM18xdJtBKssP6Wzy5wncCmk7fHm1nLD31N+SARYcPuMutGHgIwQrNB/czR3e6g7o+2C8J0nC0kPM95VBWAyChTOqPsvcBHKcxreZe9aNywclpVOtXJit05q3O3PfLvJHH3QoPTRpzsP38pOw==" """},   
                                 
                ]
EXAMPLE_NUMBER =1

import os
import ssl
import requests
import base64
import markdown as md
from flask import Flask, render_template, request, session, url_for, flash, redirect, jsonify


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
REDIRECT_URI_CALLBACK      = 'http://localhost:5100/callback'
REDIRECT_URI_REFRESH       = 'http://localhost:5100/refresh'
REDIRECT_URI_GET_TRANSACTIONS  = 'http://localhost:5100/get_transactions'
REDIRECT_URI_SHOW_TRANSACTIONS  = 'http://localhost:5100/show_transactions'
# AUTH_URL        = 'https://oauth-sandbox.rabobank.nl/openapi/sandbox/oauth2/authorize'
AUTH_URL        = 'https://oauth-sandbox.rabobank.nl/openapi/sandbox/oauth2-premium/authorize'
TOKEN_URL       = 'https://oauth-sandbox.rabobank.nl/openapi/sandbox/oauth2-premium/token'
API_URL         = f'https://api-sandbox.rabobank.nl/openapi/sandbox/payments/insight/accounts/{ACCOUNT}/transactions?bookingStatus=booked&dateFrom=2021-01-18T02:41:10.529Z&dateTo=2021-08-18T02:41:10.529Z'
SCOPE           = 'bai.accountinformation.read'
PEM_FILES       = {
                    "SANDBOX_WITH_OWN_CERTIFICATE":     {"files": {"RefreshToken":"../secrets/lidl-kv-RaboApi-RefreshToken","Certificate":"../secrets/lidl-kv-RaboApi-cert.pem", "Key":"../secrets/lidl-kv-RaboApi-key.pem","KeyDecrypted":"../secrets/lidl-kv-RaboApi-key.pem"} },
                    "SANDBOX_WITH_EXAMPLE_CERTIFICATE": {"files": {"RefreshToken":"lidl-kv-RaboApi-RefreshToken","Certificate":"example-cert.pem",         "Key":"example-key.pem",        "KeyDecrypted":"example-key.pem"} }
                     }
EXAMPLE_CERTIFICATE = 'MIIDkDCCAnigAwIBAgIEWs3AJDANBgkqhkiG9w0BAQsFADCBiTELMAkGA1UEBhMCTkwxEDAOBgNVBAgMB1V0cmVjaHQxEDAOBgNVBAcMB1V0cmVjaHQxETAPBgNVBAoMCFJhYm9iYW5rMRwwGgYDVQQLDBNPbmxpbmUgVHJhbnNhY3Rpb25zMSUwIwYDVQQDDBxQU0QyIEFQSSBQSSBTZXJ2aWNlcyBTYW5kYm94MB4XDTE4MDQxMTA3NTgyOFoXDTIzMDQxMTA3NTgyOFowgYkxCzAJBgNVBAYTAk5MMRAwDgYDVQQIDAdVdHJlY2h0MRAwDgYDVQQHDAdVdHJlY2h0MREwDwYDVQQKDAhSYWJvYmFuazEcMBoGA1UECwwTT25saW5lIFRyYW5zYWN0aW9uczElMCMGA1UEAwwcUFNEMiBBUEkgUEkgU2VydmljZXMgU2FuZGJveDCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBANoAjqGWUgCIm2F+0sBSEwLal+T3u+uldLikpxHCB8iL1GD7FrRjcA+MVsxhvHly7vRsHK+tQyMSaeK782RHpY33qxPLc8LmoQLb2EuiQxXj9POYkYBQ74qkrZnvKVlR3WoyQWeDOXnSY2wbNFfkP8ET4ElwyuIIEriwYhab0OIrnnrO8X82/SPZxHwEd3aQjQ6uhiw8paDspJbS5WjEfuwY16KVVUYlhbtAwGjvc6aK0NBm+LH9fMLpAE6gfGZNy0gzMDorVNbkQK1IoAGD8p9ZHdB0F3FwkILEjUiQW6nK+/fKDNJ0TBbpgZUpY8bR460qzxKdeZ1yPDqX2Cjh6fkCAwEAATANBgkqhkiG9w0BAQsFAAOCAQEAYL4iD6noMJAt63kDED4RB2mII/lssvHhcxuDpOm3Ims9urubFWEpvV5TgIBAxy9PBinOdjhO1kGJJnYi7F1jv1qnZwTV1JhYbvxv3+vk0jaiu7Ew7G3ASlzruXyMhN6t6jk9MpaWGl5Uw1T+gNRUcWQRR44g3ahQRIS/UHkaV+vcpOa8j186/1X0ULHfbcVQk4LMmJeXqNs8sBAUdKU/c6ssvj8jfJ4SfrurcBhY5UBTOdQOXTPY85aU3iFloerx7Oi9EHewxInOrU5XzqqTz2AQPXezexVeAQxP27lzqCmYC7CFiam6QBr06VebkmnPLfs76n8CDc1cwE6gUl0rMA=='
EXAMPLE_SIGNATURE = 'ckfJsOBu3DRPVQzqIpwte8tUMxg6Mb6ThuA7hH3LuvZtjr8DS4OIKCRPTuC0IgyoCsUciD4CIa2hOWTZHf5tdQsXpruyem7GldFUA2zQFErC9wtAFxGSRs4f+sIKiX5knY//snxlq7xrZVtLc/jqBOBvy/X771SE2GIjtODVO3dcjXR5lnFIc+7uQBSXji9q13JhdJrkNJQt+XlbE0Z5FDTWsu1ZfLa+5Ky7S7+RGANyI02nCekHYc3Un8qdv3g46zw1TubL+HtZyao9mUor576jGiI/gBu9in/IXbZ7typ9kaAmN9iNR1Cw/9sbPJUtydTt1TWn0JWifPtr/+FjBQ=='

CERT_FILE = PEM_FILES[SCENARIO]["files"]["Certificate"]
KEY_FILE  = PEM_FILES[SCENARIO]["files"]["Key"]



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
            #print(cert.serial_number, 'Expected Value: 624583834518426863953369589407442566406719103362')
            return cert.serial_number


    def get_refresh_token(self):

        with open(self.refresh_token_file, "r") as refresh_token_file:
            refresh_token = refresh_token_file.read()
            #print(f"RefreshToken: {refresh_token}")
            return refresh_token

credentials = Credentials(
    client_id               = CLIENT_ID,
    client_secret           = CLIENT_SECRET,
    pem_cert_file           = PEM_FILES[SCENARIO]["files"]["Certificate"],
    pem_key_file            = PEM_FILES[SCENARIO]["files"]["Key"],
    pem_key_decrypted_file  = PEM_FILES[SCENARIO]["files"]["KeyDecrypted"],
    refresh_token_file      = PEM_FILES[SCENARIO]["files"]["RefreshToken"]
    
    )

@app.route('/')
def index():
    
    
    
# Read markdown text from a file
    with open("README.md", "r") as f:
        md_text = f.read()

    # Convert to HTML
    html_content = md.markdown(md_text)

    # Pass both original and rendered versions to template
    return render_template("index.html", 
                           raw_markdown=md_text, 
                           rendered_html=html_content)    
    
    
    #return render_template('index.html', session=session)

@app.route('/vars')
def vars():
   
    return render_template('vars.html', session=session)

@app.route('/message')
def message():
    message = request.args.get('message')
    return render_template('message.html', message=message)

@app.route('/consent')
def consent():
    # Step 1: Redirect user to authorization page
    authorization_uri = (f'{AUTH_URL}?response_type=code&client_id={CLIENT_ID}'
                         f'&redirect_uri={REDIRECT_URI_CALLBACK}&scope={SCOPE}')
    result = redirect(authorization_uri) #Redirect to authorization server (Rabobank) to get authorization code
    set_session_vars()

    return result

@app.route('/refresh')
def refresh():
    set_session_vars()

    """_summary_
    This function gets a new access token using the refresh token, then redirects to the transactions page.
    We could also integrate this into the transactions function.
    The refresh page can only be accessed after the user has authorized the application and the access token has been stored in the session.
    
    Returns:
        _type_: _description_
    """

    REFRESH_TOKEN = session.get('00_REFRESH_TOKEN', None)
    if  not REFRESH_TOKEN:
        redirect_url =url_for('message', message="No refresh token found")

        return redirect(redirect_url)

    string = credentials.client_id + ":" + credentials.client_secret
    authorisation_base64 = base64.b64encode(string.encode())
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Authorization': f'Basic {authorisation_base64.decode()}',
    }

    data = {
        'grant_type'     : 'refresh_token',
        'refresh_token'  : REFRESH_TOKEN
    }

    token_response = requests.post(TOKEN_URL, headers=headers, data=data)
    if token_response.status_code != 200:
        return redirect(f'/message?message=Failed to get access token: {token_response.status_code} ({token_response.text}')



    token_json                  = token_response.json()
       

    access_token                = token_json.get('access_token', None)
    refresh_token               = token_json.get('refresh_token', None)
    
    print(f"New Access Token: {access_token}")
    print(f"New Refresh Token: {refresh_token}")    
    session['00_ACCESS_TOKEN']         = access_token
    session['00_REFRESH_TOKEN']        = refresh_token
    
    session['99_TOKEN_JSON']        = token_json
    

    return redirect(REDIRECT_URI_GET_TRANSACTIONS)

@app.route('/callback')
def callback():
    set_session_vars()

    """_summary_
    This function handles the callback from the authorization server after the user has authorized the application.
    It retrieves the authorization code from the request, exchanges it for an access token, and stores the access token and refresh token in the session.
    Returns:
        _type_: _description_
    """
    AUTHORIZATION_CODE = request.args.get('code')
    if not AUTHORIZATION_CODE:
        redirect_url =url_for('message', message="No authorisation code found")

        return redirect(redirect_url)


    string = credentials.client_id + ":" + credentials.client_secret
    authorisation_base64 = base64.b64encode(string.encode())
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Authorization': f'Basic {authorisation_base64.decode()}',
    }


    data = {
        'grant_type'    : 'authorization_code',
        'code'          : AUTHORIZATION_CODE,
        'redirect_uri'  : REDIRECT_URI_CALLBACK
    }

    token_response = requests.post(TOKEN_URL, headers=headers, data=data)
    if token_response.status_code != 200:
        redirect_url =url_for("message", message=f"Failed to get access token: {token_response.status_code} ({token_response.text})")

        return redirect(redirect_url)


    token_json                  = token_response.json()
    #print(f"Token Response: \n{token_json}\n\n") 

       

    access_token                = token_json['access_token']
    refresh_token               = token_json.get('refresh_token', None)
    

    session['99_TOKEN_JSON']           = token_json
    session['00_ACCESS_TOKEN']         = access_token
    session['00_REFRESH_TOKEN']        = refresh_token
    
        
    return redirect(REDIRECT_URI_GET_TRANSACTIONS)


@app.route('/get_transactions')
def get_transactions():
    set_session_vars()
    access_token = session.get('00_ACCESS_TOKEN', None)
    #print(f"Access Token: {access_token}")
    if not access_token:
        redirect_url =url_for('message', message="Access token not found")

        return redirect(redirect_url)

    # Generate Digest and Signature
    #---------------------------------------
    
    digest          = generate_digest(body=b"")                 # Empty body for this api
    serialnumber    = credentials.certificate_serialnumber
    date            = EXAMPLE_VALUES[EXAMPLE_NUMBER]["Date"]         #"Thu, 18 Mar 2021 15:10:46 GMT"
    x_request_id    = EXAMPLE_VALUES[EXAMPLE_NUMBER]["X-Request-ID"]    #"e9c96b7e-8470-410a-937c-396fe9512fea"  
    
    signature       = generate_signature(date=date, digest=digest,  x_request_id=x_request_id)  


    
    headers = {
        "X-IBM-Client-Id"           : f"{CLIENT_ID}",
        "Authorization"             : f"Bearer {access_token}",
        "Signature-Certificate"     : credentials.certificate_der_string,  
        "PSU-IP-Address"            : "",
        "X-Request-ID"              : x_request_id,
        "Digest"                    : digest, 
        "Signature"                 : f"keyId=\"{serialnumber}\",algorithm=\"rsa-sha512\",headers=\"date digest x-request-id\",signature=\"{signature}\"",#ckfJsOBu3DRPVQzqIpwte8tUMxg6Mb6ThuA7hH3LuvZtjr8DS4OIKCRPTuC0IgyoCsUciD4CIa2hOWTZHf5tdQsXpruyem7GldFUA2zQFErC9wtAFxGSRs4f+sIKiX5knY//snxlq7xrZVtLc/jqBOBvy/X771SE2GIjtODVO3dcjXR5lnFIc+7uQBSXji9q13JhdJrkNJQt+XlbE0Z5FDTWsu1ZfLa+5Ky7S7+RGANyI02nCekHYc3Un8qdv3g46zw1TubL+HtZyao9mUor576jGiI/gBu9in/IXbZ7typ9kaAmN9iNR1Cw/9sbPJUtydTt1TWn0JWifPtr/+FjBQ==\"",
        "Date"                      : date,
        "accept"                    : "application/json"
    }
    
    print('Headers:\n', headers)

    
    response = requests.get(API_URL, headers=headers, cert=(CERT_FILE, KEY_FILE))
    session['transactions']=response.json()
    
    if response.status_code != 200:
        #print(f"\n\n Response:  {response.json()}\n\n")
        redirect_url =url_for('message', message=f"API call failed: {response.status_code}:{response.text}")

        return redirect(redirect_url)
    
    #jsonify(response.json())

    return redirect('/show_transactions')

@app.route('/show_transactions')
def show_transactions():
    set_session_vars()
    transactions=session.get('transactions', None)
    return render_template("show_transactions.html"
                           , transactions=transactions)    
    
    
   
    
def set_session_vars():
    ### Put variables in session for easy access in templates
    session['ACCOUNT']                = ACCOUNT
    session['CLIENT_ID']              = CLIENT_ID
    session['CLIENT_SECRET']          = CLIENT_SECRET               
    session['REDIRECT_URI_CALLBACK']  = REDIRECT_URI_CALLBACK
    session['REDIRECT_URI_REFRESH']   = REDIRECT_URI_REFRESH
    session['REDIRECT_URI_GET_TRANSACTIONS'] = REDIRECT_URI_GET_TRANSACTIONS
    session['REDIRECT_URI_SHOW_TRANSACTIONS']= REDIRECT_URI_SHOW_TRANSACTIONS
    session['AUTH_URL']               = AUTH_URL
    session['TOKEN_URL']              = TOKEN_URL
    session['API_URL']                = API_URL
    session['SCOPE']                  = SCOPE
    session['PEM_FILES']              = PEM_FILES
    session['SCENARIO']               = SCENARIO
    
    session['LOCAL_URL']              = request.url  if session.get('LOCAL_URL', None) == None else session['LOCAL_URL'] + " <BR> " + request.url
    session['CERT_FILE']              = CERT_FILE
    session['KEY_FILE']               = KEY_FILE
    session['00_TLS_VERSION']         = tls_version
    
    
@app.route('/restart')
def restart():
    if session:
        session.clear()

    return redirect('/')


def generate_digest(body=b""):
 
    # WORKING VERSION: digest          = base64.b64encode(hashes.Hash(hashes.SHA512()).finalize()).decode() 
    # Empty body results in: sha-512=z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg==
    
    digest = hashes.Hash(hashes.SHA512())
    digest.update(body)  # body must be of type bytes
    digest_final = digest.finalize()
    encoded_digest = f"sha-512={base64.b64encode(digest_final).decode()}"
    #print("📦 Digest (Base64):\n", encoded_digest)
    return encoded_digest  # Returns the digest in the format sha-512=base64_encoded_value
  
def generate_signature(digest, date, x_request_id):
        

    signing_string_dict={
        "date"                      : date, #"Tue, 15 Nov 2020 08:12:31 GMT", #"Thu, 18 Mar 2021 15:10:46 GMT",
        "digest"                    : digest, #"sha-512=z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg==",
        "x-request-id"              : x_request_id #"594d27d0-26d7-47dc-9d62-c307616220b6"#"e9c96b7e-8470-410a-937c-396fe9512fea"
    }

    signing_string=f"""date: {signing_string_dict['date']}\ndigest: {signing_string_dict['digest']}\nx-request-id: {signing_string_dict['x-request-id']}"""
    #print(f"📦 Signing String:\n{repr(signing_string)}")
    signing_string_binary = signing_string.encode('utf-8')

    # Sign the message with SHA512
    signature = credentials.private_key.sign(
        signing_string_binary,
        padding.PKCS1v15(),
        hashes.SHA512()
    )

    # Encode the signature in Base64
    signature_b64 = base64.b64encode(signature).decode()
    #print("📦 Signature (Base64):\n", signature_b64)

    # Verify the signature
    try:
        credentials.public_key.verify(
            base64.b64decode(signature_b64),
            signing_string_binary,
            padding.PKCS1v15(),
            hashes.SHA512()
        )
        #print("✅ Signature verified successfully.")
    except Exception as e:
        pass
        #print("❌ Signature verification failed:", str(e))
        
        
    return signature_b64  # Returns the signature in Base64 format


if __name__ == '__main__':
    print(f"\n\n\nStarting Flask app on port 5100. \nScenario: {SCENARIO}")
    print("-"*100)
    tls_version = ssl.OPENSSL_VERSION
    # print(f"Using OpenSSL version: {tls_version}")    
    app.run(debug=True, port=5100)


