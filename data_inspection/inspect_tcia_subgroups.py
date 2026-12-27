
from pathlib import Path
from collections import Counter
import pandas as pd

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

patient_ids = sorted({
    p.name.removesuffix("_flair.nii")
    for p in ROOT.glob("*_flair.nii")
})

tcia_patients = [
    patient for patient in patient_ids
    if "_TCIA" in patient
]

rows = []

for patient in tcia_patients:

    # Extract collection identifier, e.g. TCIA01
    parts = patient.split("_")

    collection = parts[1]

    rows.append({
        "patient_id": patient,
        "collection": collection
    })

df = pd.DataFrame(rows)

summary = (
    df.groupby("collection")
    .size()
    .reset_index(name="patient_count")
    .sort_values("collection")
)

output = OUTPUT_DIR / "tcia_subgroup_inventory.csv"

df.to_csv(
    OUTPUT_DIR / "tcia_patient_inventory.csv",
    index=False
)

summary.to_csv(output, index=False)

print("=" * 60)
print("TCIA SUBGROUP INVENTORY")
print("=" * 60)

print(summary.to_string(index=False))

print("\nTotal TCIA patients:", len(df))
print("Total TCIA collections:", len(summary))

print("\nReport saved:", output)
