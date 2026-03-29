# Hobbyt Marketplace MCP Server

This project implements a mock Hobbyt marketplace and exposes it through a Model Context Protocol (MCP) server over stdio.

## Project Structure

```text
BorisAleksandrov/
|-- src/
|   |-- __init__.py
|   |-- hobbyt_api.py
|   |-- resources.py
|   |-- server.py
|   `-- tools.py
|-- tests/
|   |-- test_hobbyt_api.py
|   `-- test_mcp_server.py
|-- config.json
|-- requirements.txt
`-- README.md
```

## Setup

1. Create a virtual environment:
   ```powershell
   python -m venv venv
   ```
2. Install dependencies into that environment:
   ```powershell
   venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

## Run Tests

```powershell
venv\Scripts\python.exe tests\test_hobbyt_api.py
venv\Scripts\python.exe tests\test_mcp_server.py
venv\Scripts\python.exe -m pytest
```

## Run the MCP Server

```powershell
venv\Scripts\python.exe -m src.server
```

## Implemented Tools

- `search_products`
- `get_product_details`
- `get_categories`
- `get_seller_info`
- `get_trending_products`

## Implemented Resources

- `hobbyt://catalog`
- `hobbyt://categories`
- `hobbyt://stats`

## Claude Desktop Example

Use the values from `config.json` as the base server definition. For Claude Desktop, replace the command and `PYTHONPATH` with absolute paths for this project directory and the venv Python executable.

## Phase Notes

### Phase 0: Environment Setup

- Created the project structure under `src/` and `tests/`.
- Created and used a local virtual environment in `venv/`.
- Installed the working dependency set from `requirements.txt`.
- Used `python -m src.server` as the main server entrypoint.
- Kept `config.json` simple with `PYTHONPATH=.` for local development.
- The old `anthropic-mcp` package from the original checklist is not installable from PyPI as of March 23, 2026, so the project uses the current `mcp` package directly.

### Phase 1: Mock Hobbyt API

- Implemented the `Product` dataclass and the `HobbytAPI` in `src/hobbyt_api.py`.
- Added 12 sample products across 7 categories: Knitting, Woodworking, Jewelry, Painting, Ceramics, Sewing, and General Crafts.
- Used stable demo-friendly product IDs from `p001` to `p012` instead of random IDs.
- Added search, product lookup, category listing, seller info, and trending product methods.
- Added direct API tests in `tests/test_hobbyt_api.py`.

### Phase 2: MCP Tools

- Implemented all 5 required tools in `src/tools.py`.
- Each tool returns readable `TextContent` responses for MCP clients.
- `search_products` supports text query, category, max price, and minimum rating filters.
- `get_product_details`, `get_categories`, `get_seller_info`, and `get_trending_products` all map directly to the mock API layer.
- Tool definitions and handlers are exported through `TOOLS` and `TOOL_HANDLERS`.

### Phase 3: Resources and Server

- Implemented 3 resources in `src/resources.py`: catalog, categories, and marketplace stats.
- Resources return JSON content through the current low-level `mcp` server API.
- Implemented the stdio MCP server in `src/server.py`.
- Added logging and graceful error handling for unknown tools and unknown resources.
- Added `tests/test_mcp_server.py` to validate tools, resources, and server metadata.

### Phase 4: Configuration and Integration

- Added `requirements.txt`, `config.json`, `README.md`, `.gitignore`, and `pytest.ini`.
- Verified the direct test commands:
  - `venv\Scripts\python.exe tests\test_hobbyt_api.py`
  - `venv\Scripts\python.exe tests\test_mcp_server.py`
  - `venv\Scripts\python.exe -m pytest`
- Verified dependency health with `venv\Scripts\python.exe -m pip check`.
- Verified the server starts with `venv\Scripts\python.exe -m src.server`.
- Claude Desktop itself was not available in this environment, so the config is prepared but a live Claude connection test was not performed here.
