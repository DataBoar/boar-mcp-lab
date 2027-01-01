#!/usr/bin/env python3
"""
Protocol tests for the MCP server (Step 2).

Tests discovery, schemas, invocation, responses and errors.
Uses in-memory Client with raise_exceptions=True.
"""

import asyncio
import os
import pytest
from mcp.client import Client
from server import make_server

# Synthetic mode (no BOAR_BASE_URL) vs remote mode (BOAR_BASE_URL set).
SYNTHETIC = not os.environ.get("BOAR_BASE_URL")


async def run_tests():
    """Run all tests."""
    server = make_server()
    async with Client(server, raise_exceptions=True) as client:
        # Test list tools
        result = await client.list_tools()
        assert len(result.tools) == 2
        tool = result.tools[0]
        assert tool.name == "get_scan_status"
        assert tool.description == "Get scan status from Data Boar"
        assert tool.input_schema is not None
        assert tool.input_schema["type"] == "object"
        props = tool.input_schema["properties"]
        assert "session_id" in props
        assert props["session_id"]["type"] == "string"
        assert props["session_id"].get("default") == ""
        print("✓ test_list_tools passed")

        # Test call tool
        result = await client.call_tool("get_scan_status", {})
        assert result.is_error is False
        assert len(result.content) == 1
        assert result.content[0].type == "text"
        if SYNTHETIC:
            assert "session_12345" in result.content[0].text
        assert "findings_count" in result.content[0].text

        if SYNTHETIC:
            result = await client.call_tool("get_scan_status", {"session_id": "test_session"})
            assert result.is_error is False
            assert "test_session" in result.content[0].text
        print("✓ test_call_tool_get_scan_status passed")

        result = await client.call_tool("get_findings_summary", {})
        assert result.is_error is False
        assert "by_sensitivity" in result.content[0].text
        print("✓ test_call_tool_get_findings_summary passed")

        # Test list resources (templates)
        result = await client.list_resource_templates()
        assert len(result.resource_templates) == 1
        resource = result.resource_templates[0]
        assert str(resource.uri_template) == "boar://findings/{session_id}"
        assert resource.name == "Data Boar Findings"
        assert resource.description == "Unified findings for a scan session"
        assert resource.mime_type == "application/json"
        print("✓ test_list_resources passed")

        # Test read resource
        if SYNTHETIC:
            content = await client.read_resource("boar://findings/test_session_123")
            assert len(content.contents) == 1
            resource_content = content.contents[0]
            assert resource_content.uri == "boar://findings/test_session_123"
            assert resource_content.mime_type == "application/json"
            assert "test_session_123" in resource_content.text
            assert "email_address" in resource_content.text
            assert "ssn" in resource_content.text
        else:
            # Remote mode: read the latest session's findings from the live API.
            content = await client.read_resource("boar://findings/latest")
            assert len(content.contents) == 1
            resource_content = content.contents[0]
            assert "findings" in resource_content.text
        print("✓ test_read_resource_findings passed")

        # Test list prompts
        result = await client.list_prompts()
        assert len(result.prompts) == 1
        prompt = result.prompts[0]
        assert prompt.name == "summarize_scan"
        assert prompt.description == "Summarize a scan session"
        assert len(prompt.arguments) == 1
        assert prompt.arguments[0].name == "session_id"
        assert prompt.arguments[0].required is False
        print("✓ test_list_prompts passed")

        # Test get prompt
        result = await client.get_prompt("summarize_scan", {"session_id": "test_456"})
        assert result.description == "Summarize a scan session"
        assert len(result.messages) == 1
        message = result.messages[0]
        assert message.role == "user"
        assert message.content.type == "text"
        assert "test_456" in message.content.text
        assert "findings count" in message.content.text
        print("✓ test_get_prompt_summarize_scan passed")

        # Test invalid tool arguments
        try:
            await client.call_tool("get_scan_status", {"session_id": 123})
            assert False, "Should have raised exception"
        except Exception:
            pass
        print("✓ test_invalid_tool_arguments passed")

        # Test missing resource (non-matching template)
        try:
            await client.read_resource("boar://findings/")
            assert False, "Should have raised exception"
        except Exception:
            pass
        print("✓ test_missing_resource passed")

        # Test no deprecation warnings
        import warnings
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            await client.list_tools()
            await client.call_tool("get_scan_status", {})
            await client.list_resources()
            await client.read_resource("boar://findings/latest")
            await client.list_prompts()
            await client.get_prompt("summarize_scan", {})
            deprecation_warnings = [x for x in w if "MCPDeprecationWarning" in str(x.category)]
            assert len(deprecation_warnings) == 0, f"Got deprecation warnings: {deprecation_warnings}"
        print("✓ test_no_deprecation_warnings passed")

        print("\nAll tests passed!")


if __name__ == "__main__":
    asyncio.run(run_tests())