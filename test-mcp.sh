#!/bin/bash
echo "🧪 Testing MCP Server with Inspector..."
echo "Starting MCP Inspector - open the URL it shows in browser"
npx @modelcontextprotocol/inspector docker run -i --rm -e CALENDARIFIC_API_KEY=9pxFEDxuQt5xoOg0Rn3BwlfOeuzlKlUi -e MCP_TRANSPORT=stdio calendarific-mcp-server