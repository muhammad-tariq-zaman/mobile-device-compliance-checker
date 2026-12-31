"""Check MDM-enrolled mobile devices for compliance, from a CSV.

Usage: python3 main.py sample-devices.csv
The CSV holds: device_id, user, platform, os_version, encrypted,
jailbroken, enrolled (yes/no). A device is NON-COMPLIANT when it is
not enrolled in MDM, is jailbroken or rooted, is not encrypted, or
runs an OS below the minimum version (iOS 17.0, Android 14). All
problems found on a device are listed. Devices with an unsupported
platform or an unreadable OS version are UNKNOWN. Non-compliant
devices come first, then unknown, then compliant ones.
"""
import argparse
import csv

MINIMUM_OS = {"ios": (17, 0), "android": (14,)}


def parse_version(value):
    return tuple(int(part) for part in value.strip().split("."))


def compare_versions(installed, minimum):
    length = max(len(installed), len(minimum))
    a = installed + (0,) * (length - len(installed))
    b = minimum + (0,) * (length - len(minimum))
    if a < b:
        return -1
    if a > b:
        return 1
    return 0


def load_devices(path):
    devices = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            yes = lambda value: (value or "").strip().lower() in ("yes",
                                                                  "true",
                                                                  "1")
            devices.append({
                "device_id": row["device_id"].strip(),
                "user": row["user"].strip(),
                "platform": row["platform"].strip(),
                "os_version": (row.get("os_version") or "").strip(),
                "encrypted": yes(row.get("encrypted")),
                "jailbroken": yes(row.get("jailbroken")),
                "enrolled": yes(row.get("enrolled")),
            })
    return devices


def verdict(device):
    platform = device["platform"].lower()
    if platform not in MINIMUM_OS:
        return ("UNKNOWN", f"unsupported platform {device['platform']}")
    try:
        installed = parse_version(device["os_version"])
    except ValueError:
        return ("UNKNOWN",
                f"unreadable OS version {device['os_version']!r}")
    problems = []
    if not device["enrolled"]:
        problems.append("device is not enrolled in MDM")
    if device["jailbroken"]:
        problems.append("device is jailbroken or rooted")
    if not device["encrypted"]:
        problems.append("device is not encrypted")
    minimum = MINIMUM_OS[platform]
    if compare_versions(installed, minimum) < 0:
        minimum_text = ".".join(str(part) for part in minimum)
        problems.append(f"outdated OS, minimum is "
                        f"{device['platform']} {minimum_text}")
    if problems:
        return ("NON-COMPLIANT", "; ".join(problems))
    return ("COMPLIANT", "enrolled, encrypted, OS up to date")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="devices CSV file")
    args = parser.parse_args(argv)
    devices = load_devices(args.path)
    results = [(d, *verdict(d)) for d in devices]
    order = {"NON-COMPLIANT": 0, "UNKNOWN": 1, "COMPLIANT": 2}
    results.sort(key=lambda r: (order[r[1]], r[0]["device_id"]))
    print(f"Mobile device compliance: {len(results)} devices")
    for device, label, detail in results:
        print(f"{device['device_id']} {device['user']} "
              f"({device['platform']} {device['os_version']}): "
              f"{label} - {detail}")
    counts = {v: sum(1 for _, label, _ in results if label == v)
              for v in order}
    summary = (f"{counts['COMPLIANT']} compliant, "
               f"{counts['NON-COMPLIANT']} non-compliant.")
    if counts["UNKNOWN"]:
        summary += f" {counts['UNKNOWN']} unknown."
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
