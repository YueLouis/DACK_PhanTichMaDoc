import argparse
import hashlib
import math
import re
from collections import Counter
from pathlib import Path

import pandas as pd

try:
    import pefile
except ImportError:
    pefile = None


STATIC_FEATURES = [
    "file_size_bytes",
    "byte_entropy",
    "printable_ratio",
    "line_count",
    "string_count",
    "url_count",
    "suspicious_extension_token_count",
    "network_token_count",
    "registry_token_count",
    "file_operation_token_count",
    "impact_token_count",
    "is_pe",
    "pe_section_count",
    "pe_import_dll_count",
    "pe_import_function_count",
    "pe_executable_section_count",
    "pe_has_digital_signature",
]

TOKEN_GROUPS = {
    "network_token_count": [
        "resolve-dnsname",
        "invoke-webrequest",
        "http://",
        "https://",
        "dns-query",
        "command-and-control",
        "beacon",
        "upload",
    ],
    "registry_token_count": [
        "new-itemproperty",
        "set-itemproperty",
        "hkcu:",
        "hklm:",
        "registry",
        "currentversion\\run",
    ],
    "file_operation_token_count": [
        "out-file",
        "new-item",
        "rename-item",
        "copy-item",
        "remove-item",
        "get-filehash",
        "export-csv",
    ],
    "impact_token_count": [
        "overwrite",
        "rename-item",
        "locked",
        "ransom",
        "shadow",
        "backup",
        "vssadmin",
        "wbadmin",
    ],
}

URL_PATTERN = re.compile(r"https?://[^\s\"']+", re.IGNORECASE)
SUSPICIOUS_EXTENSION_PATTERN = re.compile(
    r"\.(?:exe|dll|scr|com|lnk|ps1)(?:\b|\.)",
    re.IGNORECASE,
)
PRINTABLE_STRING_PATTERN = re.compile(rb"[\x20-\x7e]{4,}")


def calculate_entropy(data):
    if not data:
        return 0.0
    counts = Counter(data)
    length = len(data)
    return -sum(
        (count / length) * math.log2(count / length)
        for count in counts.values()
    )


def calculate_printable_ratio(data):
    if not data:
        return 0.0
    printable = sum(
        1 for value in data
        if value in (9, 10, 13) or 32 <= value <= 126
    )
    return printable / len(data)


def count_tokens(text, tokens):
    lowered = text.lower()
    return sum(lowered.count(token) for token in tokens)


def extract_pe_features(file_path):
    default = {
        "is_pe": 0,
        "pe_section_count": 0,
        "pe_import_dll_count": 0,
        "pe_import_function_count": 0,
        "pe_executable_section_count": 0,
        "pe_has_digital_signature": 0,
    }
    if pefile is None:
        return default

    try:
        pe = pefile.PE(str(file_path), fast_load=False)
    except pefile.PEFormatError:
        return default

    imports = getattr(pe, "DIRECTORY_ENTRY_IMPORT", [])
    security_index = pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_SECURITY"]
    security_directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[security_index]
    executable_sections = sum(
        1
        for section in pe.sections
        if section.Characteristics & 0x20000000
    )
    return {
        "is_pe": 1,
        "pe_section_count": len(pe.sections),
        "pe_import_dll_count": len(imports),
        "pe_import_function_count": sum(
            len(import_entry.imports)
            for import_entry in imports
        ),
        "pe_executable_section_count": executable_sections,
        "pe_has_digital_signature": int(
            security_directory.VirtualAddress != 0
            and security_directory.Size != 0
        ),
    }


def extract_features(file_path):
    data = file_path.read_bytes()
    text = data.decode("utf-8", errors="ignore")
    features = {
        "source_file": file_path.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "file_size_bytes": len(data),
        "byte_entropy": round(calculate_entropy(data), 6),
        "printable_ratio": round(calculate_printable_ratio(data), 6),
        "line_count": len(text.splitlines()),
        "string_count": len(PRINTABLE_STRING_PATTERN.findall(data)),
        "url_count": len(URL_PATTERN.findall(text)),
        "suspicious_extension_token_count": len(
            SUSPICIOUS_EXTENSION_PATTERN.findall(text)
        ),
    }
    for feature_name, tokens in TOKEN_GROUPS.items():
        features[feature_name] = count_tokens(text, tokens)
    features.update(extract_pe_features(file_path))
    return features


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Trich xuat dac trung tinh ma khong thuc thi file."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=base_dir / "danh_sach_mau_tinh.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=base_dir / "du_lieu_tinh_quan_sat.csv",
    )
    parser.add_argument(
        "--file",
        type=Path,
        help="Phan tich mot file rieng thay vi doc manifest.",
    )
    parser.add_argument("--sample-id", default="STATIC_FILE_DEMO")
    parser.add_argument("--label", default="unknown")
    args = parser.parse_args()

    rows = []
    if args.file:
        file_path = args.file.resolve()
        if not file_path.is_file():
            raise FileNotFoundError(
                "Khong tim thay file tinh: {0}".format(file_path)
            )
        row = {
            "sample_id": args.sample_id,
            "scenario_family": args.label,
        }
        row.update(extract_features(file_path))
        rows.append(row)
    else:
        manifest = pd.read_csv(args.manifest)
        for _, item in manifest.iterrows():
            file_path = (base_dir / item["relative_path"]).resolve()
            if not file_path.is_file():
                raise FileNotFoundError(
                    "Khong tim thay file tinh: {0}".format(file_path)
                )
            row = {
                "sample_id": item["sample_id"],
                "scenario_family": item["scenario_family"],
            }
            row.update(extract_features(file_path))
            rows.append(row)

    columns = [
        "sample_id",
        "scenario_family",
        "source_file",
        "sha256",
    ] + STATIC_FEATURES
    result = pd.DataFrame(rows, columns=columns)
    result.to_csv(args.output, index=False)

    if pefile is None:
        print(
            "Canh bao: chua cai pefile; dac trung PE se bang 0. "
            "Chay: pip install -r requirements.txt"
        )
    print("Da trich xuat dac trung tinh ma khong chay file:")
    print(result.drop(columns=["sha256"]).to_string(index=False))
    print("Ket qua:", args.output)


if __name__ == "__main__":
    main()
