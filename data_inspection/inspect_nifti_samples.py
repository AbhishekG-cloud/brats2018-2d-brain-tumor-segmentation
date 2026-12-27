
from pathlib import Path
import nibabel as nib
import numpy as np
import pandas as pd

# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

EXPECTED_MODALITIES = [
    "flair", "t1", "t1ce", "t2", "seg"
]

# ==========================================
# SELECT THREE PATIENTS
# ==========================================

files = list(ROOT.rglob("*.nii")) + list(ROOT.rglob("*.nii.gz"))

patient_files = {}

for file in files:

    name = file.name

    if name.endswith(".nii.gz"):
        stem = name[:-7]
    else:
        stem = name[:-4]

    patient_id, modality = stem.rsplit("_", 1)

    patient_files.setdefault(patient_id, {})[modality] = file

selected_patients = sorted(patient_files)[:3]

print("Selected patients:")
for patient in selected_patients:
    print(patient)

# ==========================================
# NIFTI INSPECTION
# ==========================================

results = []

for patient in selected_patients:

    print(f"\nInspecting patient: {patient}")

    for modality in EXPECTED_MODALITIES:

        file = patient_files[patient].get(modality)

        if file is None:
            continue

        record = {
            "patient": patient,
            "modality": modality,
            "filename": file.name,
            "readable": False,
            "shape": None,
            "voxel_spacing": None,
            "orientation": None,
            "dtype": None,
            "affine": None,
            "nan_count": None,
            "inf_count": None,
            "zero_voxels": None,
            "error": None
        }

        try:

            img = nib.load(str(file))

            data = np.asanyarray(img.dataobj)

            record["readable"] = True
            record["shape"] = str(img.shape)

            record["voxel_spacing"] = str(
                img.header.get_zooms()[:3]
            )

            record["orientation"] = str(
                nib.aff2axcodes(img.affine)
            )

            record["dtype"] = str(data.dtype)

            record["affine"] = np.array2string(
                img.affine,
                precision=3
            )

            record["nan_count"] = int(
                np.isnan(data).sum()
            )

            record["inf_count"] = int(
                np.isinf(data).sum()
            )

            record["zero_voxels"] = int(
                np.count_nonzero(data == 0)
            )

        except Exception as e:

            record["error"] = str(e)

        results.append(record)

        print(
            f"{modality.upper():8} | "
            f"Readable: {record['readable']} | "
            f"Shape: {record['shape']} | "
            f"Spacing: {record['voxel_spacing']}"
        )

# ==========================================
# SAVE REPORT
# ==========================================

df = pd.DataFrame(results)

output_file = OUTPUT_DIR / "nifti_sample_integrity.csv"

df.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("NIFTI SAMPLE INSPECTION COMPLETE")
print("=" * 60)

print(f"Files inspected: {len(df)}")
print(f"Readable files: {df['readable'].sum()}")
print(f"Unreadable files: {(~df['readable']).sum()}")

print(f"\nReport saved to: {output_file}")
