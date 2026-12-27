
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

MODALITIES = ["flair", "t1", "t1ce", "t2"]

PATIENTS = sorted({
    path.name.removesuffix("_flair.nii")
    for path in ROOT.glob("*_flair.nii")
})

results = []
errors = []


# ============================================================
# FULL MRI INTEGRITY AUDIT
# ============================================================

print("=" * 70)
print("FULL DATASET MRI IMAGE INTEGRITY AUDIT")
print("=" * 70)

print("Patients discovered:", len(PATIENTS))
print("Expected MRI volumes:", len(PATIENTS) * len(MODALITIES))


for patient_index, patient in enumerate(PATIENTS, start=1):

    print(
        f"Processing patient {patient_index}/{len(PATIENTS)}: "
        f"{patient}"
    )

    for modality in MODALITIES:

        path = ROOT / f"{patient}_{modality}.nii"

        if not path.exists():

            errors.append({
                "patient": patient,
                "modality": modality,
                "file": path.name,
                "error": "File missing"
            })

            continue

        try:

            img = nib.load(str(path))

            # Load voxel data for numerical checks
            data = np.asanyarray(img.dataobj)

            finite_mask = np.isfinite(data)

            nan_count = int(np.isnan(data).sum())
            inf_count = int(np.isinf(data).sum())

            finite_values = data[finite_mask]

            if finite_values.size > 0:

                minimum = float(np.min(finite_values))
                maximum = float(np.max(finite_values))
                mean = float(np.mean(finite_values))
                std = float(np.std(finite_values))

                zero_count = int(np.count_nonzero(data == 0))

                all_zero = bool(np.all(data == 0))

            else:

                minimum = np.nan
                maximum = np.nan
                mean = np.nan
                std = np.nan
                zero_count = 0
                all_zero = True

            # Basic header information
            shape = img.shape
            dtype = str(img.get_data_dtype())

            spacing = img.header.get_zooms()[:3]

            orientation = nib.aff2axcodes(img.affine)

            # Basic integrity flags
            readable = True

            finite_check = (
                nan_count == 0 and inf_count == 0
            )

            status = (
                "PASS"
                if finite_check and not all_zero
                else "REVIEW"
            )

            results.append({

                "patient": patient,
                "modality": modality,
                "filename": path.name,

                "readable": readable,
                "shape": str(shape),
                "dtype": dtype,

                "spacing_x": float(spacing[0]),
                "spacing_y": float(spacing[1]),
                "spacing_z": float(spacing[2]),

                "orientation": str(orientation),

                "nan_count": nan_count,
                "inf_count": inf_count,

                "minimum": minimum,
                "maximum": maximum,
                "mean": mean,
                "standard_deviation": std,

                "zero_voxel_count": zero_count,
                "all_zero": all_zero,

                "status": status
            })

        except Exception as e:

            errors.append({

                "patient": patient,
                "modality": modality,
                "file": path.name,
                "error": str(e)

            })


# ============================================================
# SAVE REPORTS
# ============================================================

df = pd.DataFrame(results)

error_df = pd.DataFrame(errors)

report_path = (
    OUTPUT_DIR / "full_mri_integrity.csv"
)

error_path = (
    OUTPUT_DIR / "full_mri_integrity_errors.csv"
)

df.to_csv(report_path, index=False)
error_df.to_csv(error_path, index=False)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("FULL MRI INTEGRITY SUMMARY")
print("=" * 70)

print("Patients discovered:", len(PATIENTS))

print("Expected MRI volumes:",
      len(PATIENTS) * len(MODALITIES))

print("Successfully inspected:", len(df))

print("Missing/unreadable files:", len(error_df))

if not df.empty:

    print("\nStatus distribution:")
    print(df["status"].value_counts())

    print("\nNaN-containing volumes:",
          (df["nan_count"] > 0).sum())

    print("Inf-containing volumes:",
          (df["inf_count"] > 0).sum())

    print("Entirely zero volumes:",
          df["all_zero"].sum())

    print("\nData type distribution:")
    print(df["dtype"].value_counts())

    print("\nShape distribution:")
    print(df["shape"].value_counts())

    print("\nSpacing distribution:")
    print(
        df[
            ["spacing_x", "spacing_y", "spacing_z"]
        ].value_counts()
    )

    print("\nResults by modality:")
    print(
        df.groupby("modality")["status"]
        .value_counts()
    )

    print("\nVolumes requiring review:")

    review_df = df[df["status"] == "REVIEW"]

    if review_df.empty:
        print("None")
    else:
        print(
            review_df[
                [
                    "patient",
                    "modality",
                    "nan_count",
                    "inf_count",
                    "all_zero",
                    "minimum",
                    "maximum"
                ]
            ].to_string(index=False)
        )

print("\n" + "=" * 70)
print("REPORTS SAVED")
print("=" * 70)

print(report_path)
print(error_path)
