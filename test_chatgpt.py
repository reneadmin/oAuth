import hashlib
import base64

def normalize_and_hash(filepath):
    # Read the file with BOM handling
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    # Normalize line endings and spaces
    content = content.replace('\r\n', '\n')           # Convert CRLF to LF
    content = content.replace('\u00A0', ' ')          # Replace non-breaking space with regular space

    # Convert to UTF-8 bytes
    utf8_bytes = content.encode('utf-8')

    print(f"Byte length after normalization: {len(utf8_bytes)}")  # Should be 2366

    # Hash and encode
    sha512_hash = hashlib.sha512(utf8_bytes).digest()
    base64_encoded = base64.b64encode(sha512_hash).decode('ascii')

    print(f"Base64(SHA512): {base64_encoded}")
    return base64_encoded

# Run the function
normalize_and_hash("SampleFile_PSD2.xml")
