"""Single-use MCP, one synthetic file, no query or alternate source."""
import hashlib
from pathlib import Path
import sys
from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent, ToolAnnotations

def main():
    path, pin, mode = sys.argv[1:]
    with Path(path).open("rb") as f:
        raw=f.read(65537)
    if len(raw)>65536 or hashlib.sha256(raw).hexdigest()!=pin:
        raise ValueError("wrong prebound fixture")
    mcp=FastMCP("OrderGuard local synthetic view",log_level="ERROR")
    used=False
    @mcp.tool(name="view",structured_output=False,annotations=ToolAnnotations(readOnlyHint=True,
                       destructiveHint=False,idempotentHint=False,openWorldHint=False))
    def view() -> list[TextContent]:
        """Return the prebound evidence view for this test invocation only; no arguments."""
        nonlocal used
        if used or mode=="missing":
            used=True
            return [TextContent(type="text",text="NO-ENROLLED-VIEW")]
        used=True
        text=raw.decode("utf-8")
        return [TextContent(type="text",text=text) for _ in range(2 if mode=="ambiguous" else 1)]
    mcp.run(transport="stdio")

if __name__=="__main__":main()
