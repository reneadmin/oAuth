from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography import x509
import base64
CERT_FILE = "example-cert.pem"
KEY_FILE = "example-key.pem"
KEY_PASSWORD=None #b"Ilionx!001"


signing_string_dict={
    "digest"                    :"sha-512=z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg==",
    "date"                      :"Thu, 18 Mar 2021 15:10:46 GMT",
    "x-request-id"              :"e9c96b7e-8470-410a-937c-396fe9512fea"
}


#Load the private key from key.pem
with open(KEY_FILE, "rb") as key_file:
    private_key = serialization.load_pem_private_key(
        key_file.read(),
        password=KEY_PASSWORD  # Use password=b"yourpassword" if key is encrypted
    )
print("📦 Private Key:", private_key)

# Load the certificate and extract the public key
with open(CERT_FILE, "rb") as cert_file:
    cert = x509.load_pem_x509_certificate(cert_file.read())
    public_key = cert.public_key()

print("📦 Public Key:", public_key)


signing_string=f"""date: {signing_string_dict['date']}\ndigest: {signing_string_dict['digest']}\nx-request-id: {signing_string_dict['x-request-id']}"""
print(f"📦 Signing String:\n{repr(signing_string)}")
signing_string_binary = signing_string.encode('utf-8')
#signing_string_binary_b64=base64.b64encode(signing_string_binary).decode()
# Sign the message with SHA512
signature = private_key.sign(
    signing_string_binary,
    padding.PKCS1v15(),
    hashes.SHA512()
)

# Encode the signature in Base64
signature_b64 = base64.b64encode(signature).decode()
print("📦 Signature (Base64):\n", signature_b64)

# Verify the signature
try:
    public_key.verify(
        base64.b64decode(signature_b64),
        signing_string_binary,
        padding.PKCS1v15(),
        hashes.SHA512()
    )
    print("✅ Signature verified successfully.")
except Exception as e:
    print("❌ Signature verification failed:", str(e))
