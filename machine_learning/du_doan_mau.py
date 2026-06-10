import argparse
from pathlib import Path

import joblib
import pandas as pd


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Du doan cac mau quan sat cua nhom 05.")
    parser.add_argument(
        "--model",
        type=Path,
        default=base_dir
        / "models"
        / "random_forest_ket_hop_tinh_dong.joblib",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=base_dir / "du_lieu_quan_sat.csv",
    )
    args = parser.parse_args()

    bundle = joblib.load(args.model)
    model = bundle["model"]
    features = bundle["features"]
    samples = pd.read_csv(args.input)

    predicted_labels = model.predict(samples[features])
    probabilities = model.predict_proba(samples[features])

    for row_index, sample in samples.iterrows():
        print("=" * 68)
        print("Mau:", sample["sample_id"])
        if "source_file" in samples.columns:
            print("File phan tich:", sample["source_file"])
        print("Nhan thuc te:", sample["scenario_family"])
        print("Du doan:", predicted_labels[row_index])
        ranked = sorted(
            zip(model.classes_, probabilities[row_index]),
            key=lambda item: item[1],
            reverse=True,
        )
        print("Xac suat theo tung lop:")
        for class_name, probability in ranked:
            print("  - {0:<20} {1:6.2f}%".format(class_name, probability * 100))


if __name__ == "__main__":
    main()
