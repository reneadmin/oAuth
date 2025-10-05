
from cryptography import x509
from cryptography.hazmat.backends import default_backend

# Load certificate from file
with open("example-cert.pem", "rb") as cert_file:
    cert_data = cert_file.read()

# Parse the certificate
certificate = x509.load_pem_x509_certificate(cert_data, default_backend())

# Get the serial number
serial_number = certificate.serial_number

# Print results
print("Serial number (decimal):", serial_number)
print("Serial number (hex):", hex(serial_number))