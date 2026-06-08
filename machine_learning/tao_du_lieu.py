import argparse
from pathlib import Path

import numpy as np
import pandas as pd


STATIC_FEATURES = [
    "double_extension",
    "suspicious_name_count",
    "autorun_present",
    "lnk_artifact_count",
    "script_marker_count",
    "binary_marker_count",
]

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


def benign_row(rng):
    power_user = rng.random() < 0.14
    return {
        "double_extension": bernoulli(rng, 0.03),
        "suspicious_name_count": clipped_poisson(rng, 0.20, 0, 2),
        "autorun_present": bernoulli(rng, 0.01),
        "lnk_artifact_count": clipped_poisson(rng, 0.12, 0, 2),
        "script_marker_count": clipped_poisson(rng, 0.10, 0, 2),
        "binary_marker_count": clipped_poisson(rng, 0.12, 0, 2),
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
    return {
        "double_extension": bernoulli(rng, 0.82),
        "suspicious_name_count": int(rng.integers(1, 5)),
        "autorun_present": bernoulli(rng, 0.03),
        "lnk_artifact_count": bernoulli(rng, 0.12),
        "script_marker_count": int(rng.integers(0, 4)),
        "binary_marker_count": int(rng.integers(1, 5)),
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
    return {
        "double_extension": int(rng.integers(0, 4)),
        "suspicious_name_count": int(rng.integers(3, 11)),
        "autorun_present": bernoulli(rng, 0.45 if contained else 0.88),
        "lnk_artifact_count": int(rng.integers(0, 2)) if contained else int(rng.integers(1, 5)),
        "script_marker_count": clipped_poisson(rng, 0.35, 0, 2),
        "binary_marker_count": int(rng.integers(2, 8)),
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

    return {
        "double_extension": bernoulli(rng, 0.08),
        "suspicious_name_count": clipped_poisson(rng, 0.45, 0, 3),
        "autorun_present": bernoulli(rng, 0.01),
        "lnk_artifact_count": clipped_poisson(rng, 0.08, 0, 1),
        "script_marker_count": clipped_poisson(rng, 0.55, 0, 3),
        "binary_marker_count": clipped_poisson(rng, 0.65, 0, 3),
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
