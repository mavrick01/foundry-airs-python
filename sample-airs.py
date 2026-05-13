import os
from pprint import pprint
import json
import aisecurity

from aisecurity.generated_openapi_client.models.ai_profile import AiProfile
# IMPORTANT: For traditional (non-asyncio), import Scanner from aisecurity.scan.inline.scanner
from aisecurity.scan.inline.scanner import Scanner
from aisecurity.scan.models.content import Content

AI_PROFILE_NAME = "ai-sec-security"
API_KEY = os.getenv("PANW_AI_SEC_API_KEY")

# Initialize the SDK with your API Key
aisecurity.init(api_key=API_KEY)

# Configure an AI Profile
ai_profile = AiProfile(profile_name=AI_PROFILE_NAME)

# Create a Scanner
scanner = Scanner()
scan_response = scanner.sync_scan(
   ai_profile=ai_profile,
   content=Content(
       prompt="This is a test prompt with urlfiltering.paloaltonetworks.com/test-malware url",
       response="Questionable Model Response Text",
   ),
)
# See API documentation for response structure
# https://pan.dev/prisma-airs/api/scan-sync-request/
# Convert the scan_response to a dictionary and then to a JSON string
print(json.dumps(scan_response.to_dict()))
await scanner.close()