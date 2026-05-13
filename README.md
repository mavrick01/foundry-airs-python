# Secure AI Workflow: AIRS + Azure Foundry

A Python script that implements a secure AI workflow combining Palo Alto Networks AI Security (AIRS) scanning with Azure AI Foundry agent responses. The script enforces security by scanning both user prompts and AI responses before allowing communication.

## Features

- **Security-First Workflow**: AIRS scans prompts and responses for security violations
- **Automated Blocking**: Content that fails AIRS scanning is automatically blocked
- **Azure Foundry Integration**: Secure communication with Azure AI agents
- **Command-Line Interface**: Pass prompts directly as arguments
- **Environment-Based Configuration**: Secure credential management via `.env` file
- **Flexible Configuration**: Override environment variables with command-line flags

## Workflow

1. **Prompt Scanning**: User prompt is scanned by AIRS using the prompt profile for security violations
2. **Approval Check**: If prompt is approved (`action: "allow"`), proceed to Foundry
3. **AI Response**: Approved prompt is sent to Azure Foundry agent
4. **Response Scanning**: AI response is scanned by AIRS using the response profile (or prompt profile if not specified) for security violations
5. **Final Output**: If response is approved, display it; otherwise show security alert

## Prerequisites

- Python 3.7+
- Access to:
  - Palo Alto Networks AI Security API
  - Azure AI Foundry project with an agent

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your actual credentials:

   ### Required for AIRS (Palo Alto Networks AI Security):
   ```env
   PANW_AI_SEC_API_KEY=your_panw_ai_sec_api_key_here
   AI_PROFILE_NAME=ai-sec-security
   AI_PROFILE_NAME_RESPONSE=ai-sec-security-response  # Optional: defaults to AI_PROFILE_NAME if not set
   ```

   ### Required for Azure Foundry:
   ```env
   AZURE_AI_PROJECT_ENDPOINT=https://<your-azure-endpoint>.services.ai.azure.com/api/projects/<project-name>
   AZURE_AGENT_NAME=mgollop-agent
   AZURE_AGENT_VERSION=13
   ```

   **Note**: If `AI_PROFILE_NAME_RESPONSE` is not set, the script will use `AI_PROFILE_NAME` for both prompt and response scanning.

## Usage

### Basic Usage

Run the script with your prompt to execute the complete security workflow:

```bash
python sample.py "Tell me about cybersecurity best practices"
```

### Command-Line Options

- `--airs-api-key`: Override PANW_AI_SEC_API_KEY for AIRS
- `--airs-profile-name`: Override AI_PROFILE_NAME for AIRS prompt scanning
- `--airs-profile-name-response`: Override AI_PROFILE_NAME_RESPONSE for AIRS response scanning
- `--foundry-endpoint`: Override AZURE_AI_PROJECT_ENDPOINT for Foundry
- `--foundry-agent-name`: Override AZURE_AGENT_NAME for Foundry
- `--foundry-agent-version`: Override AZURE_AGENT_VERSION for Foundry

### Examples

#### Successful Workflow

```bash
# Basic usage with default prompt
python sample.py

# Custom prompt
python sample.py "Explain how machine learning works"

# Override credentials
python sample.py --airs-api-key "your-key" --foundry-agent-name "custom-agent" "What is AI safety?"
```

#### Security Blocking Examples

If a prompt or response is blocked by AIRS, you'll see messages like:

```
🔍 Scanning prompt with PRISMA AIRS...
❌ PRISMA AIRS SECURITY ALERT: PROMPT BLOCKED
```

or

```
🔍 Scanning Foundry response with PRISMA AIRS...
❌ PRISMA AIRS SECURITY ALERT: RESPONSE BLOCKED
```

## File Structure

```
.
├── sample.py              # Main secure workflow script
├── sample-airs.py         # Original AIRS sample
├── sample-foundry.py      # Original Foundry sample
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Error Handling

The script includes error handling for:
- Missing required environment variables
- AIRS security violations (prompt or response blocked)
- API authentication failures
- Network connectivity issues

If an error occurs, the script will display a descriptive error message and exit with code 1.

## Security Notes

- Never commit your `.env` file to version control
- Keep your API keys and credentials secure
- Use environment-specific credential management in production

## API Documentation

- **AIRS API**: https://pan.dev/prisma-airs/api/scan-sync-request/
- **Azure AI Projects**: https://learn.microsoft.com/en-us/python/api/azure-ai-projects/</content>
<parameter name="filePath">/Users/mgollop/Documents/VScode/foundry-airs-python/README.md