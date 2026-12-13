
import json
from tool_executor import execute_tool


def parse_cpu():
    result = execute_tool("get_cpu_info")

    if not result["success"]:
        return {"error": result.get("data", "CPU information unavailable")}

    data = result["data"]

    if not isinstance(data, dict):
        return {"error": "Invalid CPU data format"}

    return {
        "processor": data.get("model", "Unknown"),
        "architecture": data.get("architecture", "Unknown"),
        "cores": data.get("cores", "Unknown"),
        "threads": data.get("threads", "Unknown"),
        "vendor": data.get("vendor", "Unknown")
    }


def parse_memory():
    result = execute_tool("get_memory_info")

    if not result["success"]:
        return {"error": result.get("data", "Memory information unavailable")}

    data = result["data"]

    if not isinstance(data, dict) or "memory_bytes" not in data:
        return {"error": "Invalid memory data format"}

    memory = data["memory_bytes"]

    return {
        "total_bytes": memory.get("total", 0),
        "used_bytes": memory.get("used", 0),
        "free_bytes": memory.get("free", 0),
        "available_bytes": memory.get("available", 0)
    }


def parse_storage():
    result = execute_tool("get_storage_info")

    if not result["success"]:
        return {"error": result.get("data", "Storage information unavailable")}

    return result["data"]


def parse_gpu():
    result = execute_tool("get_gpu_info")

    if not result["success"]:
        return {"error": result.get("data", "GPU information unavailable")}

    return result["data"]


def get_all_hardware():
    return {
        "cpu": parse_cpu(),
        "memory": parse_memory(),
        "storage": parse_storage(),
        "gpu": parse_gpu()
    }


if __name__ == "__main__":
    print(json.dumps(get_all_hardware(), indent=4))
