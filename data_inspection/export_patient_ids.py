
from pathlib import Path
import pandas as pd

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

patient_ids = sorted({
    path.name.removesuffix("_flair.nii")
    for path in ROOT.glob("*_flair.nii")
})

df = pd.DataFrame({
    "patient_id": patient_ids
})

df["cohort_prefix"] = df["patient_id"].apply(
    lambda x: (
        "2013" if "_2013_" in x
        else "CBICA" if "_CBICA_" in x
        else "TCIA" if "_TCIA" in x
        else "UNKNOWN"
    )
)

output = OUTPUT_DIR / "patient_id_inventory.csv"
df.to_csv(output, index=False)

print("=" * 60)
print("PATIENT ID INVENTORY")
print("=" * 60)

print("Total patients:", len(df))

print("\nCounts by naming family:")
print(df["cohort_prefix"].value_counts().to_string())

print("\nUnknown naming family:")
print(df[df["cohort_prefix"] == "UNKNOWN"].to_string(index=False))

print("\nReport saved:", output)
