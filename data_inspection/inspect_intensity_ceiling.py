from pathlib import Path
import nibabel as nib
import numpy as np
import pandas as pd

# ==================================================
# CONFIGURATION
# ==================================================

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

PATIENTS = [
    "Brats18_TCIA09_620_1",
    "Brats18_TCIA10_632_1",
    "Brats18_TCIA10_637_1",
    "Brats18_TCIA10_639_1",
]

MODALITIES = ["flair", "t1", "t1ce", "t2"]

TARGET_VALUE = 32767

results = []

# ==================================================
# INSPECTION
# ==================================================

for patient in PATIENTS:

    for modality in MODALITIES:

        filename = f"{patient}_{modality}.nii"
        path = ROOT / filename

        print(f"\nInspecting: {filename}")

        record = {
            "patient": patient,
            "modality": modality,
            "filename": filename,
            "readable": False,
            "dtype": None,
            "shape": None,
            "slope": None,
            "intercept": None,
            "total_voxels": None,
            "saturated_voxels": None,
            "saturated_percentage": None,
            "occupied_axis0_slices": None,
            "occupied_axis1_slices": None,
            "occupied_axis2_slices": None,
            "max_axis0_slice_voxels": None,
            "max_axis1_slice_voxels": None,
            "max_axis2_slice_voxels": None,
            "max_slice_share_axis0": None,
            "max_slice_share_axis1": None,
            "max_slice_share_axis2": None,
            "bbox_min": None,
            "bbox_max": None,
            "error": None,
        }

        try:

            if not path.exists():
                raise FileNotFoundError(path)

            img = nib.load(str(path))

            # Inspect original stored values, without NIfTI scaling.
            proxy = img.dataobj
            data = np.asanyarray(proxy.get_unscaled())

            record["readable"] = True
            record["dtype"] = str(data.dtype)
            record["shape"] = str(data.shape)

            record["slope"] = proxy.slope
            record["intercept"] = proxy.inter

            total_voxels = data.size

            mask = data == TARGET_VALUE

            count = int(np.count_nonzero(mask))

            record["total_voxels"] = total_voxels
            record["saturated_voxels"] = count

            record["saturated_percentage"] = (
                count / total_voxels * 100
            )

            if count > 0:

                # Spatial bounding box
                coordinates = np.where(mask)

                bbox_min = [
                    int(axis.min()) for axis in coordinates
                ]

                bbox_max = [
                    int(axis.max()) for axis in coordinates
                ]

                record["bbox_min"] = str(bbox_min)
                record["bbox_max"] = str(bbox_max)

                # Concentration along each axis
                for axis in range(3):

                    other_axes = tuple(
                        i for i in range(3) if i != axis
                    )

                    slice_counts = np.count_nonzero(
                        mask, axis=other_axes
                    )

                    occupied = int(
                        np.count_nonzero(slice_counts)
                    )

                    maximum = int(slice_counts.max())

                    share = maximum / count * 100

                    record[
                        f"occupied_axis{axis}_slices"
                    ] = occupied

                    record[
                        f"max_axis{axis}_slice_voxels"
                    ] = maximum

                    record[
                        f"max_slice_share_axis{axis}"
                    ] = share

            print("Stored dtype:", data.dtype)
            print("Saturated voxels:", count)
            print(
                "Saturated percentage:",
                round(record["saturated_percentage"], 6)
            )

            if count:
                print("Bounding box:", bbox_min, bbox_max)

        except Exception as e:

            record["error"] = str(e)

            print("ERROR:", e)

        results.append(record)


# ==================================================
# SAVE REPORT
# ==================================================

df = pd.DataFrame(results)

output_file = (
    OUTPUT_DIR / "intensity_ceiling_investigation.csv"
)

df.to_csv(output_file, index=False)

# ==================================================
# SUMMARY
# ==================================================

print("\n" + "=" * 65)
print("INTENSITY CEILING INVESTIGATION SUMMARY")
print("=" * 65)

print("Total files expected:", len(PATIENTS) * len(MODALITIES))
print("Readable files:", df["readable"].sum())
print("Unreadable files:", (~df["readable"]).sum())

print(
    "Files containing 32767:",
    (df["saturated_voxels"].fillna(0) > 0).sum()
)

print(
    "Total voxels equal to 32767:",
    df["saturated_voxels"].fillna(0).sum()
)

print("\nResults by patient and modality:")

print(
    df[
        [
            "patient",
            "modality",
            "dtype",
            "saturated_voxels",
            "saturated_percentage",
            "max_slice_share_axis2",
            "bbox_min",
            "bbox_max",
        ]
    ].to_string(index=False)
)

print("\nReport saved:", output_file)