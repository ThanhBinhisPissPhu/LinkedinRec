from app.core.llm import gemini_flash, gemini_pro
from app.agent.tools import TOOLS

def load_gemini_with_tools(model_name: str = "gemini-flash"):
    if model_name == "gemini-flash":
        llm = gemini_flash
    elif model_name == "gemini-pro":
        llm = gemini_pro
    else:
        raise ValueError(f"Model {model_name} not supported")

    return llm.bind_tools(TOOLS)


def initialize_gemini_with_tools():
    global gemini_flash_with_tools, gemini_pro_with_tools
    gemini_flash_with_tools = load_gemini_with_tools(model_name="gemini-flash")
    gemini_pro_with_tools = load_gemini_with_tools(model_name="gemini-pro")

initialize_gemini_with_tools()