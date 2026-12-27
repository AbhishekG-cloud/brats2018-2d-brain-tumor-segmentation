
from pathlib import Path
import pandas as pd


ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

PROJECT_ROOT = ROOT.parent

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

RELEVANT_EXTENSIONS = {
    ".csv", ".tsv", ".txt", ".json", ".yaml", ".yml",
    ".md", ".xlsx", ".xls", ".xml", ".zip", ".7z", ".rar"
}

SKIP_DIRS = {
    ".venv", ".git", "__pycache__", "node_modules"
}

results = []


def inspect_file(path, location):
    results.append({
        "location": location,
        "filename": path.name,
        "extension": path.suffix.lower(),
        "size_mb": round(path.stat().st_size / (1024 ** 2), 3)
    })


print("=" * 65)
print("HGG / LGG METADATA DISCOVERY")
print("=" * 65)

print("\nDataset root:", ROOT)
print("Project root:", PROJECT_ROOT)


# ------------------------------------------------------------
# 1. Search inside dataset root
# ------------------------------------------------------------

print("\nSearching dataset root...")

for path in ROOT.rglob("*"):

    if not path.is_file():
        continue

    if any(part in SKIP_DIRS for part in path.parts):
        continue

    if path.suffix.lower() in RELEVANT_EXTENSIONS:
        inspect_file(path, "dataset_root")


# ------------------------------------------------------------
# 2. Check immediate project-root files
# ------------------------------------------------------------

print("\nChecking project-root files...")

for path in PROJECT_ROOT.iterdir():

    if path.is_file() and path.suffix.lower() in RELEVANT_EXTENSIONS:
        inspect_file(path, "project_root")


# ------------------------------------------------------------
# 3. Check for HGG / LGG directory structure
# ------------------------------------------------------------

print("\nChecking cohort directories...")

for name in ["HGG", "LGG"]:

    candidates = [
        PROJECT_ROOT / name,
        ROOT / name
    ]

    for folder in candidates:

        if folder.exists() and folder.is_dir():

            patient_dirs = [
                p for p in folder.iterdir() if p.is_dir()
            ]

            print(
                f"{folder}: EXISTS | "
                f"Patient directories: {len(patient_dirs)}"
            )

        else:
            print(f"{folder}: NOT FOUND")


# ------------------------------------------------------------
# 4. Save metadata inventory
# ------------------------------------------------------------

df = pd.DataFrame(results)

output_file = (
    OUTPUT_DIR / "cohort_metadata_inventory.csv"
)

df.to_csv(output_file, index=False)


# ------------------------------------------------------------
# 5. Summary
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("METADATA DISCOVERY SUMMARY")
print("=" * 65)

print("Relevant files found:", len(df))

if not df.empty:

    print("\nFiles discovered:")
    print(
        df[
            ["location", "filename", "extension", "size_mb"]
        ].to_string(index=False)
    )

else:
    print("No relevant metadata files found.")

print("\nReport saved:", output_file)
