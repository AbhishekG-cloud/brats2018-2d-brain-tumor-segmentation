# Brain MRI Preprocessing and Through-Plane Resampling

A reproducible Python codebase for inspecting, validating, filtering, and resampling multimodal 3D brain MRI volumes and their segmentation masks.

The project focuses on scientifically correct MRI preprocessing, with particular attention to physical image geometry, through-plane resolution, and preservation of segmentation labels.

## Project Objective

The objective is to develop a modular preprocessing pipeline that can:

- Load multimodal 3D brain MRI volumes and corresponding segmentation masks.
- Inspect image dimensions, voxel spacing, orientation, and affine transformations.
- Validate geometric compatibility between MRI modalities and segmentation masks.
- Apply controlled through-plane low-pass filtering.
- Resample MRI volumes to specified voxel spacings.
- Resample segmentation masks using label-preserving interpolation.
- Generate reproducible dataset manifests and processing reports.

The preprocessing pipeline is designed to support subsequent CNN-based brain tumour segmentation experiments.

## Research Scope

The initial dataset target is **BraTS 2018**.

The planned MRI modalities are:

- T1
- T1 Contrast Enhanced (T1ce)
- T2
- FLAIR

The segmentation masks will be processed separately from MRI intensities to preserve their discrete label values.

Dataset access and local availability are pending. No experimental results are claimed at this stage.

## Technical Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| MRI file handling | NiBabel |
| Numerical computation | NumPy, SciPy |
| Data handling | Pandas |
| Visualization | Matplotlib, Seaborn |
| Configuration | PyYAML |
| Testing | Pytest |
| Development | VS Code |
| Execution environment | Google Colab / Kaggle |

The preprocessing pipeline is intended to run on CPU and does not require GPU acceleration.

## Repository Structure

```text
brats2018-2d-brain-tumor-segmentation/
│
├── configs/             # Preprocessing configurations
├── experiments/         # Experiment-specific records
├── notebooks/           # Dataset inspection and validation
├── results/             # Generated reports and outputs
│
├── src/
│   ├── data/            # Dataset loading and indexing
│   ├── evaluation/      # Preprocessing validation and metrics
│   ├── models/          # Reserved for later model development
│   ├── preprocessing/   # Filtering and resampling
│   ├── training/        # Reserved for later model development
│   └── utils/           # Shared utilities
│
├── tests/               # Unit tests
├── requirements.txt
└── README.md
```

## Scientific and Engineering Principles

The implementation will follow these principles:

1. Respect NIfTI physical geometry and affine transformations.
2. Determine the through-plane direction from image geometry rather than assuming a fixed array axis.
3. Keep filtering and resampling as separate operations.
4. Use appropriate continuous interpolation for MRI intensities.
5. Use nearest-neighbour interpolation for segmentation masks.
6. Preserve raw data and never overwrite original files.
7. Record preprocessing parameters and processing metadata.
8. Maintain patient-level traceability.
9. Validate transformations using synthetic volumes before processing the full dataset.
10. Avoid claiming that synthetic degradation perfectly reproduces real MRI acquisition.

## Development Status

This repository is under active development.

| Component | Status |
|---|---|
| Initial repository structure | Created |
| Dataset access | Pending |
| Dataset loader and manifest | Not implemented |
| Geometry inspection | Not implemented |
| Image-mask alignment validation | Not implemented |
| Through-plane filtering | Not implemented |
| MRI resampling | Not implemented |
| Segmentation-mask resampling | Not implemented |
| Automated tests | Not implemented |
| Processing reports | Not implemented |

## Installation

Clone the repository:

```bash
git clone https://github.com/AbhishekG-cloud/brats2018-2d-brain-tumor-segmentation.git
cd brats2018-2d-brain-tumor-segmentation
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Testing

Unit tests will use small synthetic 3D volumes. Running the tests should not require downloading the full BraTS dataset.

```bash
pytest
```

## Reproducibility

Important preprocessing parameters will be maintained in configuration files. Processing logs and dataset manifests will record the transformations applied to each patient.

Raw MRI data, processed volumes, and model artifacts should not be committed to GitHub.

## Acknowledgement

The project is intended for academic and research purposes. Dataset usage will follow the applicable BraTS data-access conditions and licensing requirements.

**Research status:** Preprocessing codebase development.