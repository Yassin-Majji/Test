from typing import Dict, Tuple


def parse_config(filename: str) -> Dict:
    required_keys = {
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT"
    }

    config: Dict = {}

    try:
        with open(filename, "r") as f:
            for line_number, line in enumerate(f, start=1):
                line = line.strip()

                # ignore empty & comments
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    raise ValueError(f"[Line {line_number}] Invalid format (missing '=')")

                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if key not in required_keys and key != "SEED":
                    raise ValueError(f"[Line {line_number}] Unknown key: {key}")

                if key in config:
                    raise ValueError(f"[Line {line_number}] Duplicate key: {key}")

                # ---------- WIDTH / HEIGHT ----------
                if key in ["WIDTH", "HEIGHT"]:
                    try:
                        value = int(value)
                    except ValueError:
                        raise ValueError(f"[Line {line_number}] {key} must be integer")

                    if value <= 0:
                        raise ValueError(f"[Line {line_number}] {key} must be > 0")

                # ---------- ENTRY / EXIT ----------
                elif key in ["ENTRY", "EXIT"]:
                    parts = value.split(",")

                    if len(parts) != 2:
                        raise ValueError(f"[Line {line_number}] {key} must be format x,y")

                    try:
                        x = int(parts[0].strip())
                        y = int(parts[1].strip())
                    except ValueError:
                        raise ValueError(f"[Line {line_number}] {key} must contain integers")

                    value = (x, y)

                # ---------- PERFECT ----------
                elif key == "PERFECT":
                    if value.lower() == "true":
                        value = True
                    elif value.lower() == "false":
                        value = False
                    else:
                        raise ValueError(f"[Line {line_number}] PERFECT must be True/False")

                # ---------- SEED ----------
                elif key == "SEED":
                    try:
                        value = int(value)
                    except ValueError:
                        raise ValueError(f"[Line {line_number}] SEED must be integer")

                # ---------- OUTPUT FILE ----------
                elif key == "OUTPUT_FILE":
                    if not value:
                        raise ValueError(f"[Line {line_number}] OUTPUT_FILE cannot be empty")

                config[key] = value

        # ---------- CHECK MISSING ----------
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Missing required key: {key}")

        # ---------- FINAL VALIDATION ----------
        width = config["WIDTH"]
        height = config["HEIGHT"]

        ex, ey = config["ENTRY"]
        tx, ty = config["EXIT"]

        # bounds check
        if not (0 <= ex < width and 0 <= ey < height):
            raise ValueError("ENTRY out of bounds")

        if not (0 <= tx < width and 0 <= ty < height):
            raise ValueError("EXIT out of bounds")

        if config["ENTRY"] == config["EXIT"]:
            raise ValueError("ENTRY and EXIT cannot be the same")

        return config

    except FileNotFoundError:
        print("Error: Config file not found")
        return None

    except PermissionError:
        print("Error: Permission denied")
        return None

    except ValueError as e:
        print(f"Config Error: {e}")
        return None