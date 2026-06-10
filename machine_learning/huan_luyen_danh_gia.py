import argparse
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split

from tao_du_lieu import DYNAMIC_FEATURES, STATIC_FEATURES


FEATURE_SETS = {
    "chi_dac_trung_tinh": STATIC_FEATURES,
    "chi_dac_trung_dong": DYNAMIC_FEATURES,
    "ket_hop_tinh_dong": STATIC_FEATURES + DYNAMIC_FEATURES,
}

CONFIG_LABELS = {
    "chi_dac_trung_tinh": "Chỉ đặc trưng tĩnh",
    "chi_dac_trung_dong": "Chỉ đặc trưng động",
    "ket_hop_tinh_dong": "Kết hợp tĩnh + động",
}

FEATURE_LABELS = {
    "file_size_bytes": "Kích thước tệp",
    "byte_entropy": "Entropy byte",
    "printable_ratio": "Tỷ lệ byte in được",
    "line_count": "Số dòng nội dung",
    "string_count": "Số chuỗi in được",
    "url_count": "Số URL trong tệp",
    "suspicious_extension_token_count": "Token phần mở rộng đáng ngờ",
    "network_token_count": "Token liên quan mạng",
    "registry_token_count": "Token liên quan Registry",
    "file_operation_token_count": "Token thao tác tệp",
    "impact_token_count": "Token liên quan impact",
    "is_pe": "Là tệp PE",
    "pe_section_count": "Số section PE",
    "pe_import_dll_count": "Số DLL import",
    "pe_import_function_count": "Số hàm import",
    "pe_executable_section_count": "Số section thực thi",
    "pe_has_digital_signature": "Có chữ ký số",
    "dropped_file_count": "Số tệp được thả",
    "dns_query_count": "Số truy vấn DNS",
    "http_request_count": "Số yêu cầu HTTP",
    "process_create_count": "Số tiến trình được tạo",
    "registry_write_count": "Số lần ghi Registry",
    "persistence_artifact_count": "Số dấu vết persistence",
    "network_share_copy_count": "Số lần sao chép qua share",
    "file_create_count": "Số tệp được tạo",
    "file_overwrite_count": "Số tệp bị ghi đè",
    "file_rename_count": "Số tệp bị đổi tên",
    "note_file_created": "Có ransom note",
    "destructive_command_marker_count": "Số marker lệnh phá hoại",
    "impacted_directory_count": "Số thư mục bị tác động",
    "fake_exfil_bytes": "Số byte dữ liệu staging",
}


def create_model():
    return RandomForestClassifier(
        n_estimators=400,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )


def save_model_comparison(metrics_df, output_path):
    plot_df = metrics_df.copy()
    plot_df["cau_hinh"] = plot_df["cau_hinh"].map(CONFIG_LABELS)
    plot_df = plot_df.set_index("cau_hinh")[
        ["accuracy", "macro_precision", "macro_recall", "macro_f1"]
    ]
    plot_df = plot_df.rename(
        columns={
            "accuracy": "Độ chính xác",
            "macro_precision": "Precision vĩ mô",
            "macro_recall": "Recall vĩ mô",
            "macro_f1": "F1 vĩ mô",
        }
    )
    axis = plot_df.plot(kind="bar", figsize=(10, 6), ylim=(0, 1.05), rot=0)
    axis.set_title("So sánh Random Forest theo nhóm đặc trưng")
    axis.set_xlabel("Cấu hình")
    axis.set_ylabel("Điểm")
    axis.grid(axis="y", alpha=0.25)
    axis.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()


def save_feature_importance(model, feature_names, output_path, csv_path):
    importance_df = pd.DataFrame(
        {"feature": feature_names, "importance": model.feature_importances_}
    ).sort_values("importance", ascending=False)
    importance_df.to_csv(csv_path, index=False)

    top = importance_df.head(15).sort_values("importance").copy()
    top["feature_label"] = top["feature"].map(FEATURE_LABELS)
    plt.figure(figsize=(10, 7))
    plt.barh(top["feature_label"], top["importance"], color="#2f6f8f")
    plt.title("15 đặc trưng quan trọng nhất - mô hình kết hợp")
    plt.xlabel("Mức độ quan trọng")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()


def train_and_evaluate(dataset, observed, output_dir, model_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)

    train_df, test_df = train_test_split(
        dataset,
        test_size=0.25,
        random_state=42,
        stratify=dataset["scenario_family"],
    )

    metrics_rows = []
    trained_models = {}
    test_predictions = {}

    for config_name, features in FEATURE_SETS.items():
        model = create_model()
        model.fit(train_df[features], train_df["scenario_family"])
        predictions = model.predict(test_df[features])

        precision, recall, f1, _ = precision_recall_fscore_support(
            test_df["scenario_family"],
            predictions,
            average="macro",
            zero_division=0,
        )
        metrics_rows.append(
            {
                "cau_hinh": config_name,
                "so_dac_trung": len(features),
                "accuracy": accuracy_score(test_df["scenario_family"], predictions),
                "macro_precision": precision,
                "macro_recall": recall,
                "macro_f1": f1,
            }
        )

        report = classification_report(
            test_df["scenario_family"],
            predictions,
            digits=4,
            zero_division=0,
        )
        (output_dir / "classification_report_{0}.txt".format(config_name)).write_text(
            report,
            encoding="utf-8",
        )
        trained_models[config_name] = model
        test_predictions[config_name] = predictions

    metrics_df = pd.DataFrame(metrics_rows).sort_values("macro_f1", ascending=False)
    metrics_df.to_csv(output_dir / "so_sanh_mo_hinh.csv", index=False)
    save_model_comparison(metrics_df, output_dir / "so_sanh_mo_hinh.png")

    combined_name = "ket_hop_tinh_dong"
    combined_model = trained_models[combined_name]
    combined_features = FEATURE_SETS[combined_name]
    combined_predictions = test_predictions[combined_name]

    figure, axis = plt.subplots(figsize=(8, 7))
    ConfusionMatrixDisplay.from_predictions(
        test_df["scenario_family"],
        combined_predictions,
        cmap="Blues",
        xticks_rotation=25,
        ax=axis,
        colorbar=False,
    )
    axis.set_title("Ma trận nhầm lẫn - đặc trưng tĩnh + động")
    axis.set_xlabel("Nhãn dự đoán")
    axis.set_ylabel("Nhãn thực tế")
    figure.tight_layout()
    figure.savefig(output_dir / "ma_tran_nham_lan_ket_hop.png", dpi=180)
    plt.close(figure)

    save_feature_importance(
        combined_model,
        combined_features,
        output_dir / "do_quan_trong_dac_trung.png",
        output_dir / "do_quan_trong_dac_trung.csv",
    )

    for config_name, model in trained_models.items():
        joblib.dump(
            {
                "model": model,
                "features": FEATURE_SETS[config_name],
                "config_name": config_name,
            },
            model_dir / "random_forest_{0}.joblib".format(config_name),
        )

    observed_predictions = combined_model.predict(observed[combined_features])
    observed_probabilities = combined_model.predict_proba(observed[combined_features])
    metadata_columns = [
        column
        for column in [
            "sample_id",
            "source_type",
            "scenario_family",
            "source_file",
            "sha256",
        ]
        if column in observed.columns
    ]
    prediction_df = observed[metadata_columns].copy()
    prediction_df = prediction_df.rename(columns={"scenario_family": "nhan_thuc_te"})
    prediction_df["du_doan"] = observed_predictions
    prediction_df["du_doan_dung"] = prediction_df["nhan_thuc_te"] == prediction_df["du_doan"]
    for index, class_name in enumerate(combined_model.classes_):
        prediction_df["xac_suat_{0}".format(class_name)] = observed_probabilities[:, index]
    prediction_df.to_csv(output_dir / "du_doan_3_kich_ban.csv", index=False)

    summary_lines = [
        "TỔNG KẾT MACHINE LEARNING - NHÓM 05",
        "",
        "Số mẫu huấn luyện/kiểm thử: {0}/{1}".format(len(train_df), len(test_df)),
        "Nguồn dataset: dữ liệu mô phỏng có biến thiên, seed=42.",
        "Ba mẫu OBS_* là đặc trưng quan sát từ lab, chỉ dùng để dự đoán minh họa.",
        "",
        "SO SÁNH MÔ HÌNH",
        metrics_df.to_string(index=False),
        "",
        "DỰ ĐOÁN BA KỊCH BẢN",
        prediction_df.to_string(index=False),
        "",
        "GIỚI HẠN",
        "Các chỉ số này đánh giá proof-of-concept trên dataset mô phỏng,",
        "không được diễn giải là độ chính xác trên malware ngoài thực tế.",
    ]
    (output_dir / "tong_ket_ml.txt").write_text("\n".join(summary_lines), encoding="utf-8")

    return metrics_df, prediction_df


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Huan luyen va danh gia Random Forest nhom 05.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=base_dir / "data" / "du_lieu_huan_luyen.csv",
    )
    parser.add_argument(
        "--observed",
        type=Path,
        default=base_dir / "du_lieu_quan_sat.csv",
    )
    parser.add_argument("--output-dir", type=Path, default=base_dir / "results")
    parser.add_argument("--model-dir", type=Path, default=base_dir / "models")
    args = parser.parse_args()

    dataset = pd.read_csv(args.dataset)
    observed = pd.read_csv(args.observed)
    required_columns = set(STATIC_FEATURES + DYNAMIC_FEATURES + ["scenario_family"])
    for name, frame in [("dataset", dataset), ("observed", observed)]:
        missing = sorted(required_columns.difference(frame.columns))
        if missing:
            raise ValueError("{0} thieu cot: {1}".format(name, ", ".join(missing)))

    metrics_df, prediction_df = train_and_evaluate(
        dataset,
        observed,
        args.output_dir,
        args.model_dir,
    )

    print("\n=== SO SANH MO HINH ===")
    print(metrics_df.to_string(index=False))
    print("\n=== DU DOAN BA KICH BAN QUAN SAT ===")
    print(prediction_df.to_string(index=False))
    print("\nKet qua da luu tai:", args.output_dir)


if __name__ == "__main__":
    main()
