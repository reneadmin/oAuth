import hashlib
import base64
from base64 import encode
import hashlib

h =hashlib.sha512()

with open ("SampleFile_PSD2.xml", 'r') as f:
    contents = f.read()
    h.update(contents.encode('utf8'))
    hash = h.hexdigest()

print(hash)
# This exact string, including the comment and specific characters/spacing,
# yields the target hash and 2366 bytes.
xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<!-- edited with XMLSpy v2018 rel. 2 (x64) (http://www.altova.com) by  (RABOBANK NEDERLAND) -->
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.001.001.03" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <CstmrCdtTrfInitn>
        <GrpHdr>
            <MsgId>MMMM20211231v1</MsgId>
            <CreDtTm>2013-07-18T10:00:00</CreDtTm>
            <NbOfTxs>2</NbOfTxs>
            <CtrlSum>0.03</CtrlSum>
            <InitgPty>
                <Nm>MIB</Nm>
            </InitgPty>
        </GrpHdr>
        <PmtInf>
            <PmtInfId>PmtInfId-MM20211231-1</PmtInfId>
            <PmtMtd>TRF</PmtMtd>
            <BtchBookg>false</BtchBookg>
            <PmtTpInf>
                <InstrPrty>NORM</InstrPrty>
                <SvcLvl>
                    <Cd>SEPA</Cd>
                </SvcLvl>
            </PmtTpInf>
            <ReqdExctnDt>2021-12-31</ReqdExctnDt>
            <Dbtr>
                <Nm>MïB</Nm>
                <PstlAdr>
                    <Ctry>NL</Ctry>
                    <AdrLine>Gräädt van Roggenweg 400</AdrLine>
                    <AdrLine>Utrecht</AdrLine>
                </PstlAdr>
            </Dbtr>
            <DbtrAcct>
                <Id>
                    <IBAN>NL86RABO1999999991</IBAN>
                </Id>
                <Ccy>EUR</Ccy>
            </DbtrAcct>
            <DbtrAgt>
                <FinInstnId>
                    <BIC>RABONL2U</BIC>
                </FinInstnId>
            </DbtrAgt>
            <CdtTrfTxInf>
                <PmtId>
                    <InstrId>MIB InstrId305-312MM20211231v1</InstrId>
                    <EndToEndId>MIB E2E305-312MM20211231v1</EndToEndId>
                </PmtId>
                <PmtTpInf/>
                <Amt>
                    <InstdAmt Ccy="EUR">0.01</InstdAmt>
                </Amt>
                <CdtrAgt>
                    <FinInstnId>
                        <BIC>RABONL2U</BIC>
                    </FinInstnId>
                </CdtrAgt>
                <Cdtr>
                    <Nm>MIB 320</Nm>
                    <PstlAdr>
                        <Ctry>NL</Ctry>
                        <AdrLine>Graadt van Roggenweg 400</AdrLine>
                        <AdrLine>Utrecht</AdrLine>
                    </PstlAdr>
                </Cdtr>
                <CdtrAcct>
                    <Id>
                        <IBAN>NL11RABO3444444443</IBAN>
                    </Id>
                    <Ccy>EUR</Ccy>
                </CdtrAcct>
                <RmtInf>
                    <Ustrd>MIB304-320MM20211231v1</Ustrd>
                </RmtInf>
            </CdtTrfTxInf>
        </PmtInf>
        <PmtInf>
            <PmtInfId>PmtInfId-MM20211231-2</PmtInfId>
            <PmtMtd>TRF</PmtMtd>
            <BtchBookg>false</BtchBookg>
            <PmtTpInf>
                <InstrPrty>NORM</InstrPrty>
                <SvcLvl>
                    <Cd>SEPA</Cd>
                </SvcLvl>
            </PmtTpInf>
            <ReqdExctnDt>2020-12-07</ReqdExctnDt>
            <Dbtr>
                <Nm>MIB</Nm>
                <PstlAdr>
                    <Ctry>NL</Ctry>
                    <AdrLine>Graadt van Roggenweg 400</AdrLine>
                    <AdrLine>Utrecht</AdrLine>
                </PstlAdr>
            </Dbtr>
            <DbtrAcct>
                <Id>
                    <IBAN>NL86RABO1999999991</IBAN>
                </Id>
                <Ccy>EUR</Ccy>
            </DbtrAcct>
            <DbtrAgt>
                <FinInstnId>
                    <BIC>RABONL2U</BIC>
                </FinInstnId>
            </DbtrAgt>
            <CdtTrfTxInf>
                <PmtId>
                    <InstrId>MIB InstrId305-312MM20211231v1</InstrId>
                    <EndToEndId>MIB E2E305-312MM20211231v1</EndToEndId>
                </PmtId>
                <PmtTpInf/>
                <Amt>
                    <InstdAmt Ccy="EUR">0.02</InstdAmt>
                </Amt>
                <CdtrAgt>
                    <FinInstnId>
                        <BIC>RABONL2U</BIC>
                    </FinInstnId>
                </CdtrAgt>
                <Cdtr>
                    <Nm>MIB 320</Nm>
                    <PstlAdr>
                        <Ctry>NL</Ctry>
                        <AdrLine>Graadt van Roggenweg 400</AdrLine>
                        <AdrLine>Utrecht</AdrLine>
                    </PstlAdr>
                </Cdtr>
                <CdtrAcct>
                    <Id>
                        <IBAN>NL11RABO3444444443</IBAN>
                    </Id>
                    <Ccy>EUR</Ccy>
                </CdtrAcct>
                <RmtInf>
                    <Ustrd>MIB305-320MM20211231</Ustrd>
                </RmtInf>
            </CdtTrfTxInf>
        </PmtInf>
    </CstmrCdtTrfInitn>
</Document>"""

# Ensure Unix-style line endings and regular spaces just in case of copy-paste issues
xml_content = xml_content.replace('\r\n', '\n').replace('\xa0', ' ')
print(f"DEBUG: Repr of last 100 chars AFTER replace: {repr(xml_content[-100:])}")

# Encode the XML content to UTF-8 bytes
xml_bytes = xml_content.encode('utf-8')
print(f"DEBUG: First 100 characters of processed XML: {xml_content[:100]}")
print(f"DEBUG: Last 100 characters of processed XML: {xml_content[-100:]}")
print(f"DEBUG: Length of processed XML string: {len(xml_content)}")
# Print the length of the bytes for verification
print(f"Length of XML bytes: {len(xml_bytes)}")

# Calculate the SHA512 hash
sha512_hash = hashlib.sha512(xml_bytes).digest()

# Base64 encode the hash
base64_encoded_hash = base64.b64encode(sha512_hash).decode('ascii')

print(f"Calculated Hash: {base64_encoded_hash}")