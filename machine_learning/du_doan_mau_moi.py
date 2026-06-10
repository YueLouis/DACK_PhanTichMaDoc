import argparse
from pathlib import Path

import joblib
import pandas as pd

from tao_du_lieu import DYNAMIC_FEATURES
from trich_xuat_dac_trung_tinh import STATIC_FEATURES, extract_features


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description=(
            "Trich static tu file, ghep dynamic tu sandbox va du doan "
            "bang mo hinh ket hop."
        )
    )
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--dynamic-csv", type=Path, required=True)
    parser.add_argument(
        "--model",
        type=Path,
        default=base_dir
        / "models"
        / "random_forest_ket_hop_tinh_dong.joblib",
    )
    args = parser.parse_args()

    if not args.file.is_file():
        raise FileNotFoundError("Khong tim thay file: {0}".format(args.file))

    dynamic_df = pd.read_csv(args.dynamic_csv)
    if len(dynamic_df) != 1:
        raise ValueError("Dynamic CSV phai co dung mot dong cho mau moi.")
    missing_dynamic = sorted(
        set(DYNAMIC_FEATURES).difference(dynamic_df.columns)
    )
    if missing_dynamic:
        raise ValueError(
            "Dynamic CSV thieu cot: {0}".format(", ".join(missing_dynamic))
        )

    static_values = extract_features(args.file)
    sample = {
        feature: static_values[feature]
        for feature in STATIC_FEATURES
    }
    sample.update(
        {
            feature: dynamic_df.iloc[0][feature]
            for feature in DYNAMIC_FEATURES
        }
    )

    bundle = joblib.load(args.model)
    model = bundle["model"]
    features = bundle["features"]
    frame = pd.DataFrame([sample])
    predicted = model.predict(frame[features])[0]
    probabilities = model.predict_proba(frame[features])[0]

    print("=" * 68)
    print("File:", args.file.resolve())
    print("SHA256:", static_values["sha256"])
    print("Du doan:", predicted)
    print("Xac suat theo tung lop:")
    for class_name, probability in sorted(
        zip(model.classes_, probabilities),
        key=lambda item: item[1],
        reverse=True,
    ):
        print("  - {0:<20} {1:6.2f}%".format(class_name, probability * 100))


if __name__ == "__main__":
    main()
