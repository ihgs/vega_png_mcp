from typing import Any
import json
from io import BytesIO
import base64
import vl_convert as vlc
from mcp.server.fastmcp import FastMCP, Image
from PIL import Image as PILImage
from PIL.PngImagePlugin import PngInfo

mcp = FastMCP("vega-png")

def is_vegalite_spec(spec: dict[str, Any]) -> bool:
    """
    Check if the given specification is a Vega-Lite specification.

    Args:
        spec (dict[str, Any]): The specification to check.
    Returns:
        bool: True if the specification is a Vega-Lite spec, False otherwise.
    """
    schema = spec.get("$schema", "")
    return "vega-lite" in schema    

@mcp.tool()
async def vega_to_png(vega_spec: dict[str, Any]) -> Image:
    """
    Convert a Vega or Vega-Lite specification to a PNG image.

    Args:
        vega_spec (dict[str, Any]): The Vega or Vega-Lite specification as a dictionary.

    Returns:
        Image: A PNG image with the embedded specification.
    """
    if is_vegalite_spec(vega_spec):
        png_raw_data = vlc.vegalite_to_png(vl_spec=vega_spec, scale=2)
    else:
        png_raw_data = vlc.vega_to_png(vg_spec=vega_spec, scale=2)
    image = PILImage.open(BytesIO(png_raw_data))
    metadata = PngInfo()
    vl_spec_str = json.dumps(vega_spec)
    metadata.add_text("vega:spec", vl_spec_str)
    output = BytesIO()
    image.save(output, format="PNG", pnginfo=metadata)
    return Image(data=output.getvalue(), format="png")

@mcp.tool()
async def extract_vega_spec(png_data: str) -> dict[str, Any]:
    """
    Extract the embedded Vega or Vega-Lite specification from a PNG image.

    Args:
        png_data (string): A PNG image embed base64 containing an embedded Vega or Vega-Lite specification.

    Returns:
        dict[str, Any]: The extracted Vega or Vega-Lite specification as a dictionary.
    """
    image = PILImage.open(BytesIO(base64.b64decode(png_data)))
    if image.text:
        vl_spec_str = image.text.get("vega:spec")
        if vl_spec_str:
            import json
            vl_spec = json.loads(vl_spec_str)
            return vl_spec
        else:
            raise ValueError("No Vega or Vega-Lite specification found in PNG metadata.")
    raise ValueError("No metadata found in PNG image.")


def main():
    # Initialize and run the server
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()