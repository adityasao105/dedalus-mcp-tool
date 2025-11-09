# MCP Tool: Firebase DB Query Tool for Dedalus MCP Server

This repository implements an MCP tool using Dedalus Labs’ open MCP framework.  
The tool allows a natural-language prompt from a user (via your frontend) to query data stored in Firebase (NoSQL) and return an answer.

## What it does
- Listens as an MCP server (HTTP) with `tools/call` endpoint.  
- Accepts requests from the agent (via Dedalus SDK) specifying tool name `db_query_tool`, with arguments: `prompt` (NL question) and optional `params` (e.g., collection name, filter).  
- Connects to Firebase, runs a query/aggregation based on the prompt and params.  
- Formats the result and returns it to the MCP client/agent.

## Setup
1. Copy `.env.example` → `.env`, and fill in your Firebase credentials (e.g., service account key path, database URL).  
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
