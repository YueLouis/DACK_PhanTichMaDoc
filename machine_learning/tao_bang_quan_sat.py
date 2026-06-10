import argparse
from pathlib import Path

import pandas as pd

from tao_du_lieu import DYNAMIC_FEATURES
from trich_xuat_dac_trung_tinh import STATIC_FEATURES


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Ghep dac trung tinh va dong cua ba mau lab."
    )
    parser.add_argument(
        "--static",
        type=Path,
        default=base_dir / "du_lieu_tinh_quan_sat.csv",
    )
    parser.add_argument(
        "--dynamic",
        type=Path,
        default=base_dir / "du_lieu_dong_quan_sat.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=base_dir / "du_lieu_quan_sat.csv",
    )
    args = parser.parse_args()

    static_df = pd.read_csv(args.static)
    dynamic_df = pd.read_csv(args.dynamic)
    joined = static_df.merge(
        dynamic_df,
        on=["sample_id", "scenario_family"],
        how="inner",
        validate="one_to_one",
    )
    if len(joined) != len(static_df) or len(joined) != len(dynamic_df):
        raise ValueError("Khong ghep duoc day du cac mau static va dynamic.")

    joined.insert(1, "source_type", "observed_lab_static_dynamic")
    columns = [
        "sample_id",
        "source_type",
        "scenario_family",
        "source_file",
        "sha256",
    ] + STATIC_FEATURES + DYNAMIC_FEATURES
    joined = joined[columns]
    joined.to_csv(args.output, index=False)

    print("Da ghep static + dynamic cho {0} mau quan sat.".format(len(joined)))
    print(
        joined[
            ["sample_id", "scenario_family", "source_file"]
            + STATIC_FEATURES
        ].to_string(index=False)
    )
    print("Ket qua:", args.output)


if __name__ == "__main__":
    main()
