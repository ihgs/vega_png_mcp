from typing import Any
import vl_convert as vlc
from mcp.server.fastmcp import FastMCP, Image

# Initialize FastMCP server
mcp = FastMCP("vega-png")

@mcp.tool()
async def vega_to_png(vega_spec: dict[str, Any]) -> Image:
    """
    Convert a Vega or Vega-Lite specification to a PNG image.

    Args:
        vega_spec (dict[str, Any]): The Vega or Vega-Lite specification as a dictionary.

    Returns:
        Image: A PNG image
    """
    png_data = vlc.vegalite_to_png(vl_spec=vega_spec, scale=2)
    return Image(data=png_data,format="png")

def main():
    # Initialize and run the server
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()