import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from trich_xuat_dac_trung_tinh import STATIC_FEATURES


DYNAMIC_FEATURES = [
    "dropped_file_count",
    "dns_query_count",
    "http_request_count",
    "process_create_count",
    "registry_write_count",
    "persistence_artifact_count",
    "network_share_copy_count",
    "file_create_count",
    "file_overwrite_count",
    "file_rename_count",
    "note_file_created",
    "destructive_command_marker_count",
    "impacted_directory_count",
    "fake_exfil_bytes",
]


def bernoulli(rng, probability):
    return int(rng.random() < probability)


def clipped_poisson(rng, mean, low, high):
    return int(np.clip(rng.poisson(mean), low, high))


def clipped_normal(rng, mean, standard_deviation, low, high):
    return round(
        float(np.clip(rng.normal(mean, standard_deviation), low, high)),
        6,
    )


def clipped_integer_normal(rng, mean, standard_deviation, low, high):
    return int(
        round(np.clip(rng.normal(mean, standard_deviation), low, high))
    )


def benign_row(rng):
    power_user = rng.random() < 0.14
    is_pe = bernoulli(rng, 0.65)
    return {
        "file_size_bytes": clipped_integer_normal(rng, 3900, 1800, 300, 10000),
        "byte_entropy": clipped_normal(rng, 4.75, 0.55, 2.5, 6.5),
        "printable_ratio": clipped_normal(rng, 0.94, 0.06, 0.65, 1.0),
        "line_count": clipped_integer_normal(rng, 85, 45, 5, 240),
        "string_count": clipped_integer_normal(rng, 180, 110, 15, 650),
        "url_count": clipped_poisson(rng, 0.55, 0, 4),
        "suspicious_extension_token_count": clipped_poisson(rng, 0.40, 0, 3),
        "network_token_count": clipped_poisson(rng, 1.30, 0, 7),
        "registry_token_count": clipped_poisson(rng, 1.10, 0, 6),
        "file_operation_token_count": clipped_integer_normal(rng, 8, 5, 0, 24),
        "impact_token_count": clipped_poisson(rng, 0.20, 0, 2),
        "is_pe": is_pe,
        "pe_section_count": int(rng.integers(3, 9)) if is_pe else 0,
        "pe_import_dll_count": int(rng.integers(2, 16)) if is_pe else 0,
        "pe_import_function_count": int(rng.integers(8, 121)) if is_pe else 0,
        "pe_executable_section_count": int(rng.integers(1, 3)) if is_pe else 0,
        "pe_has_digital_signature": bernoulli(rng, 0.55) if is_pe else 0,
        "dropped_file_count": clipped_poisson(rng, 0.60, 0, 4),
        "dns_query_count": clipped_poisson(rng, 2.40, 0, 8),
        "http_request_count": clipped_poisson(rng, 1.80, 0, 7),
        "process_create_count": clipped_poisson(rng, 1.80, 0, 7),
        "registry_write_count": clipped_poisson(rng, 1.10, 0, 5),
        "persistence_artifact_count": bernoulli(rng, 0.02),
        "network_share_copy_count": int(rng.integers(0, 4)) if power_user else bernoulli(rng, 0.05),
        "file_create_count": int(rng.integers(8, 31)) if power_user else clipped_poisson(rng, 3.0, 0, 12),
        "file_overwrite_count": int(rng.integers(0, 9)) if power_user else clipped_poisson(rng, 0.45, 0, 3),
        "file_rename_count": int(rng.integers(0, 8)) if power_user else clipped_poisson(rng, 0.35, 0, 3),
        "note_file_created": 0,
        "destructive_command_marker_count": 0,
        "impacted_directory_count": int(power_user),
        "fake_exfil_bytes": 0,
    }


def email_dropper_row(rng):
    stealth = rng.random() < 0.14
    is_pe = bernoulli(rng, 0.62)
    return {
        "file_size_bytes": clipped_integer_normal(rng, 5400, 950, 2200, 8500),
        "byte_entropy": clipped_normal(rng, 5.20, 0.24, 4.2, 6.2),
        "printable_ratio": clipped_normal(rng, 0.97, 0.035, 0.78, 1.0),
        "line_count": clipped_integer_normal(rng, 130, 28, 45, 220),
        "string_count": clipped_integer_normal(rng, 235, 75, 60, 520),
        "url_count": int(rng.integers(0, 3)) if stealth else int(rng.integers(2, 7)),
        "suspicious_extension_token_count": int(rng.integers(2, 7)) if stealth else int(rng.integers(6, 15)),
        "network_token_count": int(rng.integers(1, 6)) if stealth else int(rng.integers(6, 17)),
        "registry_token_count": int(rng.integers(3, 8)) if stealth else int(rng.integers(7, 16)),
        "file_operation_token_count": int(rng.integers(7, 17)) if stealth else int(rng.integers(13, 29)),
        "impact_token_count": clipped_poisson(rng, 0.35, 0, 3),
        "is_pe": is_pe,
        "pe_section_count": int(rng.integers(4, 10)) if is_pe else 0,
        "pe_import_dll_count": int(rng.integers(3, 14)) if is_pe else 0,
        "pe_import_function_count": int(rng.integers(12, 101)) if is_pe else 0,
        "pe_executable_section_count": int(rng.integers(1, 4)) if is_pe else 0,
        "pe_has_digital_signature": bernoulli(rng, 0.08) if is_pe else 0,
        "dropped_file_count": int(rng.integers(1, 4)) if stealth else int(rng.integers(3, 9)),
        "dns_query_count": int(rng.integers(0, 2)) if stealth else int(rng.integers(2, 7)),
        "http_request_count": int(rng.integers(0, 2)) if stealth else int(rng.integers(1, 6)),
        "process_create_count": int(rng.integers(0, 3)) if stealth else int(rng.integers(1, 6)),
        "registry_write_count": int(rng.integers(1, 4)) if stealth else int(rng.integers(3, 9)),
        "persistence_artifact_count": bernoulli(rng, 0.30 if stealth else 0.88),
        "network_share_copy_count": clipped_poisson(rng, 0.25, 0, 2),
        "file_create_count": int(rng.integers(0, 8)),
        "file_overwrite_count": clipped_poisson(rng, 0.25, 0, 2),
        "file_rename_count": clipped_poisson(rng, 0.15, 0, 2),
        "note_file_created": 0,
        "destructive_command_marker_count": 0,
        "impacted_directory_count": int(rng.integers(0, 2)),
        "fake_exfil_bytes": 0 if stealth and bernoulli(rng, 0.35) else int(rng.integers(64, 1025)),
    }


def usb_worm_row(rng):
    contained = rng.random() < 0.14
    is_pe = bernoulli(rng, 0.58)
    return {
        "file_size_bytes": clipped_integer_normal(rng, 5000, 900, 2000, 8000),
        "byte_entropy": clipped_normal(rng, 5.18, 0.26, 4.1, 6.2),
        "printable_ratio": clipped_normal(rng, 0.97, 0.035, 0.78, 1.0),
        "line_count": clipped_integer_normal(rng, 116, 26, 40, 210),
        "string_count": clipped_integer_normal(rng, 220, 70, 55, 500),
        "url_count": int(rng.integers(0, 2)) if contained else int(rng.integers(1, 4)),
        "suspicious_extension_token_count": int(rng.integers(2, 6)) if contained else int(rng.integers(5, 14)),
        "network_token_count": int(rng.integers(1, 5)) if contained else int(rng.integers(5, 14)),
        "registry_token_count": int(rng.integers(2, 7)) if contained else int(rng.integers(6, 14)),
        "file_operation_token_count": int(rng.integers(8, 18)) if contained else int(rng.integers(16, 32)),
        "impact_token_count": clipped_poisson(rng, 0.20, 0, 2),
        "is_pe": is_pe,
        "pe_section_count": int(rng.integers(3, 9)) if is_pe else 0,
        "pe_import_dll_count": int(rng.integers(2, 12)) if is_pe else 0,
        "pe_import_function_count": int(rng.integers(8, 86)) if is_pe else 0,
        "pe_executable_section_count": int(rng.integers(1, 4)) if is_pe else 0,
        "pe_has_digital_signature": bernoulli(rng, 0.04) if is_pe else 0,
        "dropped_file_count": int(rng.integers(0, 5)),
        "dns_query_count": int(rng.integers(0, 4)),
        "http_request_count": int(rng.integers(0, 4)),
        "process_create_count": int(rng.integers(0, 3)),
        "registry_write_count": int(rng.integers(2, 8)),
        "persistence_artifact_count": bernoulli(rng, 0.25),
        "network_share_copy_count": int(rng.integers(0, 4)) if contained else int(rng.integers(5, 31)),
        "file_create_count": int(rng.integers(2, 14)),
        "file_overwrite_count": clipped_poisson(rng, 0.45, 0, 3),
        "file_rename_count": clipped_poisson(rng, 0.35, 0, 3),
        "note_file_created": 0,
        "destructive_command_marker_count": 0,
        "impacted_directory_count": int(rng.integers(1, 5)),
        "fake_exfil_bytes": 0,
    }


def ransomware_row(rng):
    early_stage = rng.random() < 0.17
    if early_stage:
        created = int(rng.integers(4, 31))
        overwritten = int(rng.integers(3, created + 1))
        renamed = int(rng.integers(2, overwritten + 1))
    else:
        created = int(rng.integers(40, 151))
        overwritten = int(rng.integers(max(20, created // 2), created + 1))
        renamed = int(rng.integers(max(15, overwritten // 2), overwritten + 1))

    is_pe = bernoulli(rng, 0.70)
    return {
        "file_size_bytes": clipped_integer_normal(rng, 5100, 950, 2100, 8200),
        "byte_entropy": clipped_normal(rng, 5.13, 0.27, 4.0, 6.2),
        "printable_ratio": clipped_normal(rng, 0.97, 0.035, 0.78, 1.0),
        "line_count": clipped_integer_normal(rng, 116, 28, 40, 220),
        "string_count": clipped_integer_normal(rng, 210, 75, 45, 510),
        "url_count": clipped_poisson(rng, 0.10 if not early_stage else 0.30, 0, 2),
        "suspicious_extension_token_count": clipped_poisson(rng, 0.35, 0, 3),
        "network_token_count": clipped_poisson(rng, 0.35, 0, 3),
        "registry_token_count": int(rng.integers(3, 9)) if early_stage else int(rng.integers(6, 14)),
        "file_operation_token_count": int(rng.integers(8, 19)) if early_stage else int(rng.integers(18, 37)),
        "impact_token_count": int(rng.integers(4, 16)) if early_stage else int(rng.integers(18, 51)),
        "is_pe": is_pe,
        "pe_section_count": int(rng.integers(4, 11)) if is_pe else 0,
        "pe_import_dll_count": int(rng.integers(2, 13)) if is_pe else 0,
        "pe_import_function_count": int(rng.integers(10, 96)) if is_pe else 0,
        "pe_executable_section_count": int(rng.integers(1, 5)) if is_pe else 0,
        "pe_has_digital_signature": bernoulli(rng, 0.03) if is_pe else 0,
        "dropped_file_count": clipped_poisson(rng, 1.20, 0, 5),
        "dns_query_count": clipped_poisson(rng, 0.70, 0, 4),
        "http_request_count": clipped_poisson(rng, 0.55, 0, 4),
        "process_create_count": clipped_poisson(rng, 1.40, 0, 5),
        "registry_write_count": int(rng.integers(2, 9)),
        "persistence_artifact_count": bernoulli(rng, 0.22),
        "network_share_copy_count": clipped_poisson(rng, 0.60, 0, 4),
        "file_create_count": created,
        "file_overwrite_count": overwritten,
        "file_rename_count": renamed,
        "note_file_created": bernoulli(rng, 0.35 if early_stage else 0.92),
        "destructive_command_marker_count": int(rng.integers(0, 2)) if early_stage else int(rng.integers(1, 4)),
        "impacted_directory_count": int(rng.integers(1, 4)) if early_stage else int(rng.integers(2, 8)),
        "fake_exfil_bytes": 0,
    }


GENERATORS = {
    "benign": benign_row,
    "email_dropper": email_dropper_row,
    "usb_worm": usb_worm_row,
    "ransomware_wiper": ransomware_row,
}


def build_dataset(samples_per_class, seed):
    rng = np.random.default_rng(seed)
    rows = []
    for label, generator in GENERATORS.items():
        for index in range(1, samples_per_class + 1):
            row = generator(rng)
            row["sample_id"] = "SYN_{0}_{1:04d}".format(label.upper(), index)
            row["source_type"] = "synthetic_variation"
            row["scenario_family"] = label
            rows.append(row)

    columns = ["sample_id", "source_type", "scenario_family"] + STATIC_FEATURES + DYNAMIC_FEATURES
    return pd.DataFrame(rows, columns=columns)


def main():
    parser = argparse.ArgumentParser(description="Tao dataset mo phong co bien thien cho de tai nhom 05.")
    parser.add_argument("--samples-per-class", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "du_lieu_huan_luyen.csv",
    )
    args = parser.parse_args()

    dataset = build_dataset(args.samples_per_class, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(args.output, index=False)

    print("Da tao dataset:", args.output.name)
    print("Tong so mau:", len(dataset))
    print(dataset["scenario_family"].value_counts().sort_index().to_string())
    print("Luu y: day la du lieu mo phong co bien thien, khong phai benchmark malware thuc te.")


if __name__ == "__main__":
    main()
