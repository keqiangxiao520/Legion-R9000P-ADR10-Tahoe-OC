#!/usr/bin/env python3
"""校验本仓库的 OpenCore 配置是否满足 R9000P ADR10 / AirPort_RTW89 工作栈要求。"""
import argparse
import plistlib
import sys
from pathlib import Path

ADD_REQUIRED = [
    "Lilu.kext",
    "OwlyAirLinkBridge.kext",
    "IOSkywalkFamily.kext",
    "IO80211FamilyLegacy.kext",
    "AMFIPass.kext",
    "AirPort_RTW89.kext",
    "AirPort_RTW89.kext/Contents/PlugIns/AirPortRTW89Front.kext",
]
BLOCKS_REQUIRED = ["com.apple.iokit.IOSkywalkFamily", "com.apple.driver.AppleEthernetRL"]
CONFLICTS = ["AirportRTW.kext", "AirPortRTW89Front.kext", "IO80211FamilyLegacy.kext/Contents/PlugIns/AirPortBrcmNIC.kext"]


def parse_version(text):
    if not text:
        return None
    parts = []
    for chunk in str(text).split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def main():
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=str(root / "config" / "config.sanitized.plist"))
    parser.add_argument("--oc-root", help="可选的 EFI/OC 目录，用于检查 kext 文件是否齐全")
    parser.add_argument("--allow-placeholder-smbios", action="store_true", help="把空 SMBIOS 字段当作警告")
    args = parser.parse_args()

    errors, warnings = [], []
    cfg_path = Path(args.config)
    if not cfg_path.is_file():
        print(f"ERROR: config not found: {cfg_path}")
        return 2
    try:
        cfg = plistlib.loads(cfg_path.read_bytes())
    except Exception as exc:
        print(f"ERROR: cannot parse config: {exc}")
        return 2

    kernel = cfg.get("Kernel", {})
    add = kernel.get("Add", [])
    blocks = kernel.get("Block", [])
    enabled = [e for e in add if e.get("Enabled") and e.get("BundlePath")]
    by_path = {e["BundlePath"]: e for e in enabled}

    for path in ADD_REQUIRED:
        if path not in by_path:
            errors.append(f"Kernel->Add missing enabled entry: {path}")
    if all(p in by_path for p in ADD_REQUIRED):
        order = [e["BundlePath"] for e in enabled]
        chain = [
            "Lilu.kext",
            "OwlyAirLinkBridge.kext",
            "IOSkywalkFamily.kext",
            "IO80211FamilyLegacy.kext",
            "AirPort_RTW89.kext",
            "AirPort_RTW89.kext/Contents/PlugIns/AirPortRTW89Front.kext",
        ]
        positions = [order.index(p) for p in chain]
        if positions != sorted(positions):
            errors.append("Kernel->Add load order is wrong: " + " -> ".join(chain))
    for path in CONFLICTS:
        if path in by_path:
            errors.append(f"Conflicting kext is enabled: {path}")
    for entry in enabled:
        if entry.get("BundlePath") == "itlwm.kext":
            errors.append("itlwm.kext must stay disabled when using AirPort_RTW89")

    run_darwin = (25, 0, 0)
    max_darwin = (25, 99, 99)
    for ident in BLOCKS_REQUIRED:
        candidates = [
            b for b in blocks
            if b.get("Enabled") and b.get("Strategy") == "Exclude" and b.get("Identifier") == ident
        ]
        if not candidates:
            errors.append(f"Kernel->Block missing enabled Exclude entry: {ident}")
            continue
        covered = False
        for b in candidates:
            lo = parse_version(b.get("MinKernel")) or (0, 0, 0)
            hi = parse_version(b.get("MaxKernel")) or (999, 99, 99)
            if lo <= run_darwin and hi >= max_darwin:
                covered = True
        if not covered:
            warnings.append(f"Block {ident} does not explicitly cover Darwin 25.0.0-25.99.99")

    sec = cfg.get("Misc", {}).get("Security", {})
    if sec.get("SecureBootModel") != "Disabled":
        warnings.append("Misc->Security->SecureBootModel is not Disabled")
    out = cfg.get("UEFI", {}).get("Output", {})
    if out.get("InitialMode", "") not in ("Auto", "Text", "Graphics"):
        warnings.append("UEFI->Output->InitialMode is empty; ocvalidate 1.0.9 reports it (pre-existing in tested config)")

    generic = cfg.get("PlatformInfo", {}).get("Generic", {})
    empty = [k for k in ("SystemSerialNumber", "MLB", "SystemUUID") if not str(generic.get(k, "")).strip()]
    if not generic.get("ROM"):
        empty.append("ROM")
    if empty:
        msg = "SMBIOS fields are empty placeholders: " + ", ".join(empty) + " (fill with GenSMBIOS before use)"
        (warnings if args.allow_placeholder_smbios else errors).append(msg)

    if args.oc_root:
        oc = Path(args.oc_root)
        if not oc.is_dir():
            errors.append(f"--oc-root not found: {oc}")
        else:
            for path in ADD_REQUIRED:
                if not (oc / "Kexts" / path).exists():
                    errors.append(f"Missing on disk: Kexts/{path}")
            if (oc / "Kexts/IO80211FamilyLegacy.kext/Contents/PlugIns/AirPortBrcmNIC.kext").exists():
                warnings.append("AirPortBrcmNIC.kext plugin is still present inside IO80211FamilyLegacy.kext (recommended to remove)")
            if (oc / "Kexts/AirportRTW.kext").exists():
                warnings.append("Old AirportRTW.kext remains on disk (disabled in config; can be removed)")

    for line in warnings:
        print(f"WARN: {line}")
    for line in errors:
        print(f"ERROR: {line}")
    if errors:
        print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"OK: config checks passed ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
