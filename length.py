import hashlib
import base64

FILE = 'SampleFile_PSD2.xml' # Make sure this path is correct

try:
    with open(FILE, 'r', encoding='utf-8') as f:
        xml_content = f.read()

    # Normalize line endings to Unix style for consistency
    xml_content = xml_content.replace('\r\n', '\n')
    # Replace non-breaking spaces with standard spaces
    xml_content = xml_content.replace('\xa0', ' ')

    # Encode the XML content to UTF-8 bytes
    xml_bytes = xml_content.encode('utf-8')

    # Print the length of the bytes for verification
    print(f"Length of XML bytes: {len(xml_bytes)}")

    sha512_hash = hashlib.sha512(xml_bytes).digest()
    base64_encoded_hash = base64.b64encode(sha512_hash).decode('ascii')

    print(f"Calculated Hash: {base64_encoded_hash}")

except FileNotFoundError:
    print(f"Error: The file '{FILE}' was not found. Please ensure it's in the same directory.")
except Exception as e:
    print(f"An error occurred: {e}")
    
    
    
print("_"*80)    
print ("ChatGPT solution")

with open(FILE, "r", encoding='utf-8') as f:
    content = f.read()
print(len(content)) 
f.close()


content_string = content

sha512_hash_encode = content_string.encode('utf-8')


sha512_hash= hashlib.sha512(sha512_hash_encode).digest()
#sha512_hash_decode = sha512_hash.decode('utf-8')

base64_bytes = base64.b64encode(sha512_hash)


print(f"Byte length: {len(sha512_hash)}")
#print(f"Base64 length: {len(base64_bytes)}")
#print(f"SHA512 length: {len(sha512_hash)}") 
print(f"Base64 value: {base64_bytes}")
print(f"SHA512 value: {sha512_hash}") 
print(f"SHA512 decode value: {sha512_hash_decode}") 
