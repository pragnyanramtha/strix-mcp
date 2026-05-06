from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

from strix.tools.registry import get_tool_names, get_tool_by_name

# Initialize the FastMCP server
mcp = FastMCP(
    "Strix Security Agent Server",
    dependencies=["strix-agent"]
)


def register_strix_tools():
    """Dynamically register all Strix tools with MCP."""
    tool_names = get_tool_names()
    for name in tool_names:
        func = get_tool_by_name(name)
        if func:
            # We use FastMCP's built-in @mcp.tool decorator feature manually.
            # However, since FastMCP's .add_tool or decorators might not easily take raw python functions 
            # without proper docstrings, we will let FastMCP infer the schema.
            msg = f"Adding strix tool {name}"
            print(msg)
            try:
                # Need to give a name so it has proper MCP tool mapping
                # We can't reuse decorators dynamically if we want parameter hints safely, 
                # but FastMCP allows dynamic adding via `mcp.tool()` as a decorator directly
                func.__name__ = name
                mcp.add_tool(func)
            except Exception as e:
                print(f"Error registering tool {name}: {e}")

register_strix_tools()

def main():
    import argparse
    import sys
    
    # We suppress FastMCP's own arg parsing or handle it gracefully 
    # to allow switching between stdio and sse easily.
    parser = argparse.ArgumentParser(description="Strix MCP Server")
    parser.add_argument("--sse", action="store_true", help="Run as a remote HTTP/SSE server")
    parser.add_argument("--host", default="0.0.0.0", help="Host for SSE server")
    parser.add_argument("--port", type=int, default=8000, help="Port for SSE server")
    
    # Parse only our arguments and ignore the rest that mcp.run() might want to parse internally
    args, unknown = parser.parse_known_args()
    
    if args.sse:
        print(f"Starting remote Strix MCP server on http://{args.host}:{args.port}/sse", file=sys.stderr)
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        # Defaults to stdio for local clients
        mcp.run()

if __name__ == "__main__":
    main()
