
import subprocess
import json


def run_command(command):
    """Run an approved, read-only Linux hardware command."""
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )
        return result.stdout

    except FileNotFoundError:
        return "Command not found."

    except subprocess.TimeoutExpired:
        return "Command timed out."

    except subprocess.CalledProcessError:
        return "Unable to collect this information."


def get_cpu_info():
    """Return CPU information as structured data."""
    output = run_command(["lscpu"])

    if output.startswith(("Command", "Unable")):
        return {"error": output}

    cpu = {}

    for line in output.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            cpu[key.strip()] = value.strip()

    return {
        "model": cpu.get("Model name", "Unknown"),
        "architecture": cpu.get("Architecture", "Unknown"),
        "cores": cpu.get("Core(s) per socket", "Unknown"),
        "threads": cpu.get("CPU(s)", "Unknown"),
        "vendor": cpu.get("Vendor ID", "Unknown"),
        "max_frequency": cpu.get("CPU max MHz", "Unknown")
    }


def get_memory_info():
    """Return RAM and swap information as structured data."""
    output = run_command(["free", "-b"])

    if output.startswith(("Command", "Unable")):
        return {"error": output}

    lines = output.splitlines()

    for line in lines:
        parts = line.split()

        if parts and parts[0] == "Mem:":
            values = [int(value) for value in parts[1:]]
            return {
                "memory_bytes": {
                    "total": values[0],
                    "used": values[1],
                    "free": values[2],
                    "shared": values[3],
                    "cache_available": values[4],
                    "available": values[5]
                }
            }

    return {"error": "Could not parse memory information."}


def get_storage_info():
    """Return storage devices as structured data."""
    output = run_command([
        "lsblk", "-J",
        "-o", "NAME,SIZE,TYPE,MODEL,ROTA,TRAN"
    ])

    if output.startswith(("Unable", "Command")):
        return {"error": output}

    try:
        data = json.loads(output)
        devices = []

        for device in data.get("blockdevices", []):
            if device.get("type") == "disk":
                model = (device.get("model") or "").strip()
                rota = device.get("rota")
                transport = device.get("tran")

                if model.lower() == "virtual disk":
                    storage_type = "Virtual Disk (physical type unknown)"
                elif rota in (True, "1", 1):
                    storage_type = "HDD"
                elif rota in (False, "0", 0):
                    storage_type = "SSD"
                else:
                    storage_type = "Unknown"

                devices.append({
                    "name": device.get("name", "Unknown"),
                    "size": device.get("size", "Unknown"),
                    "model": model or "Unknown",
                    "storage_type": storage_type,
                    "connection": transport.upper() if transport else "Unknown"
                })

        return {"devices": devices}

    except (json.JSONDecodeError, TypeError):
        return {"error": "Could not parse storage information."}


def get_gpu_info():
    """Return detected graphics devices as structured data."""
    output = run_command(["lspci"])

    if output.startswith(("Unable", "Command")):
        return {"error": output}

    devices = []

    for line in output.splitlines():
        if any(word in line.lower() for word in ["vga", "3d", "display"]):
            parts = line.split(":", 2)

            devices.append({
                "address": parts[0].strip(),
                "description": parts[-1].strip()
            })

    return {"devices": devices}
