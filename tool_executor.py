
from hardware_tools import (
    get_cpu_info,
    get_memory_info,
    get_storage_info,
    get_gpu_info
)

# Only these tools are allowed.
ALLOWED_TOOLS = {
    "get_cpu_info": get_cpu_info,
    "get_memory_info": get_memory_info,
    "get_storage_info": get_storage_info,
    "get_gpu_info": get_gpu_info
}


def execute_tool(tool_name):
    """
    Execute only an approved hardware inspection tool.
    Never accept arbitrary shell commands.
    """

    if tool_name not in ALLOWED_TOOLS:
        return {
            "success": False,
            "error": f"Tool '{tool_name}' is not allowed."
        }

    try:
        result = ALLOWED_TOOLS[tool_name]()

        return {
            "success": True,
            "tool": tool_name,
            "data": result
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


if __name__ == "__main__":
    result = execute_tool("get_memory_info")
    print(result)

    print("\nTesting an invalid tool:")
    print(execute_tool("delete_files"))
