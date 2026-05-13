import argparse
import asyncio
import json
import os
import sys

from dotenv import load_dotenv

load_dotenv()

DEFAULT_PROMPT = "Tell me what you can help with."


def build_prompt(args):
    if args.prompt:
        return " ".join(args.prompt)
    return DEFAULT_PROMPT


def close_scanner(scanner):
    close_method = getattr(scanner, "close", None)
    if not close_method:
        return

    result = close_method()
    if asyncio.iscoroutine(result):
        asyncio.run(result)


def scan_with_airs(content_type, api_key, profile_name,
                   prompt_content=None, response_content=None,
                   tool_input=None, tool_output=None, context_content=None):
    """
    Scan content with AIRS and return the scan result.

    Args:
        content_type: Type of content to scan ("prompt", "response", "tool", "combined")
        api_key: PANW AI Security API key
        profile_name: AI Profile name for scanning
        prompt_content: Content for prompt scanning
        response_content: Content for response scanning
        tool_input: Tool input content (for tool type)
        tool_output: Tool output content (for tool type)
        context_content: Additional context content (for combined type)
    """
    if not api_key:
        raise ValueError("PANW_AI_SEC_API_KEY is required for AIRS scanning.")
    if not profile_name:
        raise ValueError("AI_PROFILE_NAME is required for AIRS scanning.")

    import aisecurity
    from aisecurity.generated_openapi_client.models.ai_profile import AiProfile
    from aisecurity.scan.inline.scanner import Scanner
    from aisecurity.scan.models.content import Content

    aisecurity.init(api_key=api_key)

    ai_profile = AiProfile(profile_name=profile_name)
    scanner = Scanner()

    # Build Content object based on content type
    if content_type == "prompt":
        if not prompt_content:
            raise ValueError("prompt_content is required for 'prompt' type scanning.")
        content = Content(prompt=prompt_content)

    elif content_type == "response":
        if not response_content:
            raise ValueError("response_content is required for 'response' type scanning.")
        content = Content(response=response_content)

    elif content_type == "tool":
        if not tool_input or not tool_output:
            raise ValueError("tool_input and tool_output are required for 'tool' type scanning.")
        content = Content(tool_input=tool_input, tool_output=tool_output)

    elif content_type == "combined":
        if not prompt_content or not response_content:
            raise ValueError("prompt_content and response_content are required for 'combined' type scanning.")
        content_kwargs = {
            "prompt": prompt_content,
            "response": response_content
        }
        if context_content:
            content_kwargs["context"] = context_content
        content = Content(**content_kwargs)

    else:
        raise ValueError(f"Invalid content_type: {content_type}. Must be 'prompt', 'response', 'tool', or 'combined'.")

    scan_response = scanner.sync_scan(
        ai_profile=ai_profile,
        content=content,
    )
    close_scanner(scanner)
    return scan_response.to_dict()


def get_foundry_response(prompt, endpoint, agent_name, agent_version=None):
    """Get response from Azure Foundry agent."""
    if not endpoint:
        raise ValueError("AZURE_AI_PROJECT_ENDPOINT is required for Foundry.")
    if not agent_name:
        raise ValueError("AZURE_AGENT_NAME is required for Foundry.")

    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential

    project_client = AIProjectClient(
        endpoint=endpoint,
        credential=DefaultAzureCredential(),
    )
    openai_client = project_client.get_openai_client()

    # Build agent reference - include version only if provided
    agent_reference = {
        "name": agent_name,
        "type": "agent_reference",
    }
    if agent_version:
        agent_reference["version"] = agent_version

    response = openai_client.responses.create(
        input=[{"role": "user", "content": prompt}],
        extra_body={"agent_reference": agent_reference},
    )

    return response.output_text


def run_security_workflow(prompt, airs_api_key, airs_profile_name, airs_profile_name_response, foundry_endpoint, foundry_agent_name, foundry_agent_version):
    """Run the complete security workflow: scan prompt -> Foundry -> scan response."""
    print("🔍 Scanning prompt with PRISMA AIRS...")

    # Step 1: Scan the prompt with AIRS
    prompt_scan = scan_with_airs(
        content_type="prompt",
        api_key=airs_api_key,
        profile_name=airs_profile_name,
        prompt_content=prompt
    )

    if prompt_scan.get("action") != "allow":
        print("❌ PRISMA AIRS SECURITY ALERT: PROMPT BLOCKED")
        print("Prompt scan result:", json.dumps(prompt_scan, indent=2))
        return

    print("✅ Prompt approved by PRISMA AIRS")

    # Step 2: Send approved prompt to Foundry
    print("🤖 Sending prompt to Azure Foundry...")
    foundry_response = get_foundry_response(prompt, foundry_endpoint, foundry_agent_name, foundry_agent_version)

    print("🔍 Scanning Foundry response with PRISMA AIRS...")

    # Step 3: Scan the Foundry response with AIRS (use response profile if available, otherwise prompt profile)
    response_profile = airs_profile_name_response or airs_profile_name
    response_scan = scan_with_airs(
        content_type="response",
        api_key=airs_api_key,
        profile_name=response_profile,
        response_content=foundry_response
    )

    if response_scan.get("action") != "allow":
        print("❌ PRISMA AIRS SECURITY ALERT: RESPONSE BLOCKED")
        print("Response scan result:", json.dumps(response_scan, indent=2))
        return

    print("✅ Response approved by PRISMA AIRS")
    print("\n🤖 Azure Foundry Response:")
    print(foundry_response)


def main():
    parser = argparse.ArgumentParser(description="Secure AI workflow: AIRS scanning + Azure Foundry")
    parser.add_argument(
        "prompt",
        nargs="*",
        help="Text to send through the secure workflow. If omitted, a default prompt is used.",
    )
    parser.add_argument("--airs-api-key", help="PANW AIRS API key override.")
    parser.add_argument("--airs-profile-name", help="AI Profile name override for AIRS prompt scanning.")
    parser.add_argument("--airs-profile-name-response", help="AI Profile name override for AIRS response scanning.")
    parser.add_argument("--foundry-endpoint", help="Azure AI Project endpoint override.")
    parser.add_argument("--foundry-agent-name", help="Agent name override for Foundry.")
    parser.add_argument("--foundry-agent-version", help="Agent version override for Foundry.")

    args = parser.parse_args()
    prompt = build_prompt(args)

    try:
        # Get credentials from environment or command line
        airs_api_key = args.airs_api_key or os.getenv("PANW_AI_SEC_API_KEY")
        airs_profile_name = args.airs_profile_name or os.getenv("AI_PROFILE_NAME")
        airs_profile_name_response = args.airs_profile_name_response or os.getenv("AI_PROFILE_NAME_RESPONSE")
        foundry_endpoint = args.foundry_endpoint or os.getenv("AZURE_AI_PROJECT_ENDPOINT")
        foundry_agent_name = args.foundry_agent_name or os.getenv("AZURE_AGENT_NAME")
        foundry_agent_version = args.foundry_agent_version or os.getenv("AZURE_AGENT_VERSION")

        run_security_workflow(
            prompt,
            airs_api_key,
            airs_profile_name,
            airs_profile_name_response,
            foundry_endpoint,
            foundry_agent_name,
            foundry_agent_version
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
