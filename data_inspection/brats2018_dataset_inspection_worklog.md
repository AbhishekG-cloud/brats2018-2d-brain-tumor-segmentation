# BraTS 2018 Dataset Inspection --- Work Log and Evidence Report

**Report status:** Interim technical audit; final intensity-ceiling
check pending\
**Prepared:** 27 December 2026\
**Project:** Reproduction of *Generalizable DNN Model for Brain Tumor
Sub-structure Segmentation from Low-resolution 2D Multimodal MR Images*\
**Researcher context:** MSc Mathematics, NIT Kurukshetra\
**Dataset directory used by the supplied scripts:**
`D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG`

------------------------------------------------------------------------

## 1. Purpose and scope

This report documents the dataset inspection work completed so far. It
explains what each supplied Python script was designed to inspect, which
output file it generated, what the uploaded outputs actually show, and
what remains unresolved.

The inspection is a **data-integrity and consistency audit**. It is not
model training, preprocessing, resampling, segmentation remapping, or
proof of original dataset authenticity.

The original data files themselves were not uploaded into this
conversation. The analysis below is based on the 11 supplied inspection
scripts and the 15 supplied output/report files. The CSV results were
read and summarized; the underlying NIfTI volumes could not be
independently re-opened here.

### Dataset source supplied by the researcher

-   **Platform:** Kaggle
-   **Uploader shown in the supplied URL slug/context:** Vahideh Ghobadi
-   **Dataset page:**
    <https://www.kaggle.com/datasets/vahidehghobadi/brats2018/data>
-   **Provider's claimed dataset identity:** BraTS 2018
-   **Authenticity/provenance status:** NOT VERIFIED

The Kaggle page is a third-party distribution source. The supplied
inspection outputs do not establish that its files are byte-identical to
the original CBICA distribution. No original archive checksum, signed
manifest, or verified chain of custody was supplied.

------------------------------------------------------------------------

## 2. Executive summary of measured results

  -----------------------------------------------------------------------
  Inspection item                            Result from uploaded outputs
  ------------------------------ ----------------------------------------
  Unique patient IDs in                                               285
  FLAIR-based inventory          

  `2013` naming family                                                 30

  `TCIA` naming family                                                167

  `CBICA` naming family                                                88

  MRI modalities audited in full                            4 per patient

  Full MRI records                                                  1,140

  MRI records marked readable                                       1,140

  MRI records marked PASS                                           1,140

  Segmentation masks                                                  285
  found/audited                  

  Segmentation masks marked                                           285
  readable                       

  Geometry comparison records                                       1,425

  Geometry records marked PASS                                      1,425

  Segmentation masks with labels                                      257
  `{0,1,2,4}`                    

  Masks missing label 4                                                27

  Masks missing label 2                                                 1

  Masks with unexpected labels                                          0

  Empty segmentation masks                                              0

  MRI records whose observed                 16 records across 4 patients
  maximum equals 32767           

  Original dataset authenticity                              NOT VERIFIED

  Intensity-ceiling                                     NOT YET PERFORMED
  investigation (voxel           
  counts/spatial pattern)        
  -----------------------------------------------------------------------

**Important correction/precision:** the full MRI report shows 16
modality records with a maximum value of 32767: all four modalities for
each of four TCIA patients. It does **not** report how many voxels equal
32767 in each volume. Therefore, it is not yet known whether these are
isolated maximum-valued voxels or broad clipped regions.

------------------------------------------------------------------------

## 3. Patient inventory and naming-family analysis

### 3.1 `export_patient_ids.py`

**Purpose**

-   Searches the dataset root for files matching `*_flair.nii`.
-   Removes the `_flair.nii` suffix to derive patient IDs.
-   Uses a set to remove repeated patient IDs in that top-level search.
-   Classifies each ID by its text prefix into `2013`, `CBICA`, `TCIA`,
    or `UNKNOWN`.
-   Writes `inspection_reports/patient_id_inventory.csv`.

**Actual output reviewed:** `patient_id_inventory.csv`

**Measured result**

  Naming family     Patient IDs
  --------------- -------------
  TCIA                      167
  CBICA                      88
  2013                       30
  **Total**             **285**

No `UNKNOWN` family was reported in the resulting inventory.

**What this establishes**

There are 285 distinct patient identifiers discovered by the script's
top-level FLAIR filename search. Their identifiers fall into three
naming families.

**Limitations**

-   Discovery uses `ROOT.glob("*_flair.nii")`, which is not recursive.
    FLAIR files in nested subdirectories would not be included.
-   It does not independently enumerate all NIfTI files and compare
    their patient IDs against the FLAIR-derived list.
-   A set removes duplicate patient IDs from the inventory; it does not
    provide a duplicate-file audit.
-   The labels `2013`, `TCIA`, and `CBICA` are inferred from filename
    text, not independently verified clinical metadata.

### 3.2 `export_2013_patient_ids.py`

**Purpose**

-   Uses the same top-level FLAIR filename discovery.
-   Filters patient IDs beginning with `Brats18_2013_`.
-   Writes the 2013-family patient IDs to a text file.

**Actual output reviewed:** `2013_patient_ids.txt`

**Measured result**

-   30 patient IDs were exported.
-   The IDs cover numeric identifiers 0 through 29, each with the `_1`
    suffix in the supplied list.

**What this establishes**

The local FLAIR-derived inventory contains 30 patient IDs in the
`Brats18_2013_` naming family.

**Limitations**

This is an identifier export, not a grade validation or provenance
check.

### 3.3 `inspect_tcia_subgroups.py`

**Purpose**

-   Filters the FLAIR-derived patient IDs for IDs containing `_TCIA`.
-   Splits each patient ID on underscores.
-   Uses the second token as the collection identifier (for example,
    `TCIA01`).
-   Exports a patient-level inventory and a grouped count.

**Actual outputs reviewed**

-   `tcia_patient_inventory.csv`
-   `tcia_subgroup_inventory.csv`

**Measured result**

  TCIA collection     Patients
  ----------------- ----------
  TCIA01                    22
  TCIA02                    34
  TCIA03                    12
  TCIA04                     8
  TCIA05                     4
  TCIA06                     8
  TCIA08                    14
  TCIA09                    11
  TCIA10                    35
  TCIA12                     6
  TCIA13                    13
  **Total**            **167**

There are 11 collection identifiers in this inventory.

**What this establishes**

The 167 TCIA-named patient IDs are distributed across the 11 collection
labels shown above.

**Limitations**

The script parses collection names from filenames. It does not validate
those names against an independent TCIA manifest or clinical metadata.
The absence of collection labels such as TCIA07 or TCIA11 in this
inventory is an observation, not proof of an error.

------------------------------------------------------------------------

## 4. Metadata and cohort documentation discovery

### 4.1 `inspect_cohort_metadata.py`

**Purpose**

-   Recursively searches the dataset root for selected metadata/document
    extensions.
-   Checks immediate files in the parent project directory.
-   Looks for directories named `HGG` and `LGG` at two expected
    locations.
-   Writes a metadata inventory CSV.

The selected extensions are `.csv`, `.tsv`, `.txt`, `.json`, `.yaml`,
`.yml`, `.md`, `.xlsx`, `.xls`, `.xml`, `.zip`, `.7z`, and `.rar`. The
script skips directories named `.venv`, `.git`, `__pycache__`, and
`node_modules`.

**Actual output reviewed:** `cohort_metadata_inventory.csv`

**Measured result**

Two relevant files were listed, both in the immediate project root:

-   `README.md`
-   `requirements.txt`

No additional metadata files were listed by this scan.

**What this establishes**

Within the script's defined search scope and extension list, only those
two files were recorded.

**What it does not establish**

-   It does not establish that the Kaggle page itself has no license,
    citation, or provenance information.
-   It does not inspect every possible file type (for example, PDF or
    HTML).
-   It records filenames/extensions/sizes, not the contents or
    correctness of the README.
-   It does not establish original CBICA provenance.
-   It does not independently establish HGG/LGG grade labels.

The script also checks for HGG/LGG directories, but the uploaded CSV
does not preserve the console output from those directory checks. Their
existence/counts should therefore not be inferred from the CSV alone.

------------------------------------------------------------------------

## 5. Sample NIfTI inspection

### 5.1 `inspect_nifti_samples.py`

**Purpose**

-   Recursively discovers `.nii` and `.nii.gz` files.
-   Groups files by patient ID and modality suffix.
-   Selects the first three patient IDs in sorted order.
-   Attempts to load each available expected modality: FLAIR, T1, T1ce,
    T2, and segmentation.
-   Records shape, spacing, orientation, dtype, affine, NaN count, Inf
    count, and zero-voxel count.
-   Writes a sample-level CSV.

**Actual output reviewed:** `nifti_sample_integrity.csv`

**Measured result**

-   3 patients were selected.
-   5 files per patient were inspected.
-   15 files were recorded.
-   15 were readable.
-   0 were unreadable.

The selected patients were:

-   `Brats18_2013_0_1`
-   `Brats18_2013_10_1`
-   `Brats18_2013_11_1`

The sample output shows the observed image dimensions as
`(240, 240, 155)`, voxel spacing as `(1.0, 1.0, 1.0)`, orientation as
`('L', 'P', 'S')`, and data type as `int16` for the displayed records.
The recorded sample files had zero NaN and Inf counts.

**Limitations**

-   This is a three-patient sample, not the full-dataset integrity test.
-   The script selects the first three sorted patient IDs, not a
    randomized or stratified sample.
-   It does not check image-mask affine compatibility itself; that is
    handled by the geometry script.
-   It does not test archive checksums or original-source authenticity.

------------------------------------------------------------------------

## 6. Full MRI image integrity audit

### 6.1 `inspect_full_image_integrity.py`

**Purpose**

For each patient discovered from a top-level FLAIR filename, the script
checks four expected MRI files:

-   FLAIR
-   T1
-   T1ce
-   T2

For each volume it attempts to load the NIfTI, materializes the voxel
array, checks NaN/Inf values, computes minimum, maximum, mean and
standard deviation, counts zero voxels, and records shape, stored header
dtype, voxel spacing, and orientation.

It marks a record `PASS` when there are no NaN/Inf values and the volume
is not entirely zero. It writes a main CSV and an error CSV.

**Actual outputs reviewed**

-   `full_mri_integrity.csv`
-   `full_mri_integrity_errors.csv`

**Measured result**

  Check                              Result
  -------------------------------- --------
  Patients discovered                   285
  Expected MRI volumes                1,140
  Successfully inspected records      1,140
  Missing/unreadable records              0
  PASS records                        1,140
  NaN-containing volumes                  0
  Inf-containing volumes                  0
  Entirely zero volumes                   0

All 1,140 records have:

-   Shape: `(240, 240, 155)`
-   Header data type: `int16`
-   Voxel spacing: `(1.0, 1.0, 1.0)`
-   Orientation: `('L', 'P', 'S')`

The error CSV is empty (the supplied file contains no data rows).

**Interpretation**

The uploaded report supports that all expected four-modality MRI files
for the 285 FLAIR-discovered patients were readable by the script and
passed its stated numerical checks.

**Important limitations**

-   The patient list is derived from top-level FLAIR files, and each
    expected modality is then sought by an exact filename at the dataset
    root.
-   The test checks numerical readability and basic values, not
    scientific authenticity or absence of preprocessing.
-   A non-zero volume with finite values can still be incorrectly
    converted, clipped, mislabeled, or otherwise altered.
-   The report records the header dtype but does not record NIfTI
    slope/intercept scaling metadata.
-   The `PASS` label is specific to the checks coded; it is not a
    general guarantee that the image is clinically valid.

### 6.2 Intensity maximum observation

The full MRI report shows a maximum value of exactly `32767` for all
four modalities of these four patients:

-   `Brats18_TCIA09_620_1`
-   `Brats18_TCIA10_632_1`
-   `Brats18_TCIA10_637_1`
-   `Brats18_TCIA10_639_1`

That is 16 modality records across four patients.

**Not yet measured:** the number and percentage of voxels equal to
32767, their spatial distribution, and whether the stored unscaled voxel
values also equal 32767. The full MRI report only records each volume's
maximum.

**Pending follow-up:** run the separate intensity-ceiling investigation
script. Until then, saturation/clipping is a concern to investigate, not
a confirmed defect.

------------------------------------------------------------------------

## 7. Full image-mask geometry validation

### 7.1 `inspect_geometry.py`

**Purpose**

For each FLAIR-discovered patient, the script attempts to load five
NIfTI files:

-   FLAIR
-   T1
-   T1ce
-   T2
-   Segmentation

It uses FLAIR as the reference and compares each of the five files
against it for:

-   Array shape
-   Affine matrix
-   Voxel spacing
-   Orientation codes
-   Physical coordinates of selected volume corners

It records incomplete and unreadable files separately and writes the
geometry results.

**Actual outputs reviewed**

-   `full_geometry_validation.csv`
-   `geometry_incomplete_files.csv`
-   `geometry_unreadable_files.csv`

**Measured result**

  Geometry check                                Result
  ------------------------------------------- --------
  Patients discovered                              285
  Patients represented in comparison output        285
  Comparison rows                                1,425
  PASS rows                                      1,425
  FAIL rows                                          0
  Incomplete-file records                            0
  Unreadable-file records                            0
  Maximum affine element difference                  0
  Maximum world-coordinate difference                0

All modality records report matching shape, affine, spacing, and
orientation relative to FLAIR.

**Important counting detail**

The script writes five comparisons per patient, including FLAIR compared
against itself. Therefore, 1,425 rows comprise 285
reference/self-comparisons plus 1,140 comparisons of the other four
modalities against FLAIR. The 285 FLAIR self-comparisons are expected to
pass by construction.

**Interpretation**

The report supports exact header-geometry agreement among the four MRI
modalities and segmentation mask for each of the 285 discovered
patients, under the script's comparison criteria.

**Limitations**

-   The geometry script loads NIfTI headers/objects but does not
    independently establish anatomical correctness.
-   Matching affine matrices and shapes establish compatible
    voxel-to-world geometry, not that the segmentation contours are
    clinically correct.
-   The world-coordinate check uses selected volume corners; the affine
    equality check is the stronger full-matrix comparison.
-   Geometry consistency does not establish provenance or rule out a
    consistently transformed/repackaged dataset.

### 7.2 `geometry_validation.csv`

This is a separate small geometry output with 15 rows, covering the same
three sample patients and five modalities each. Its rows are all marked
PASS with zero affine and world-coordinate differences.

It is consistent with the larger full geometry report, but it is a
sample-level result and should not be counted as an additional 15
patients or 15 independent cases.

------------------------------------------------------------------------

## 8. Sample segmentation inspection

### 8.1 `inspect_segmentation.py`

**Purpose**

-   Loads segmentation masks for three explicitly listed 2013-family
    patients.
-   Finds unique label values.
-   Counts voxels for background and labels 1, 2, and 4.
-   Checks for labels outside `{0,1,2,4}`.
-   Checks whether any expected tumour labels `{1,2,4}` are absent.
-   Checks whether the mask is empty.
-   Writes a sample-level CSV.

**Actual output reviewed:** `segmentation_sample_integrity.csv`

**Measured result**

Three masks were inspected:

-   `Brats18_2013_0_1`
-   `Brats18_2013_10_1`
-   `Brats18_2013_11_1`

All three masks contain `{0,1,2,4}`. All three are non-empty. No
unexpected labels were found.

Each mask contains 8,928,000 voxels, consistent with the reported
dimensions `(240, 240, 155)`.

**Limitation**

This is a three-patient sample. The full segmentation audit below is the
relevant evidence for the complete set of discovered segmentation files.

------------------------------------------------------------------------

## 9. Full segmentation integrity audit

### 9.1 `inspect_all_segmentations.py`

**Purpose**

-   Recursively searches the dataset root for files ending in
    `_seg.nii`.
-   Attempts to load every discovered segmentation mask.
-   Records readability, dtype, unique labels, unexpected labels,
    empty-mask status, missing tumour labels, and voxel counts for
    labels 0, 1, 2, and 4.
-   Writes a full-dataset CSV.

The expected label set in the script is `{0,1,2,4}`. The script does not
remap label 3 or any other value.

**Actual output reviewed:** `full_segmentation_integrity.csv`

**Measured result**

  Check                        Result
  -------------------------- --------
  Segmentation files found        285
  Readable masks                  285
  Unreadable masks                  0
  Unexpected-label masks            0
  Empty masks                       0

**Observed label combinations**

  Unique labels in mask     Number of masks
  ----------------------- -----------------
  `{0,1,2,4}`                           257
  `{0,1,2}`                              27
  `{0,1,4}`                               1
  **Total**                         **285**

Thus:

-   27 masks do not contain label 4.
-   1 mask does not contain label 2.
-   257 masks contain all three tumour labels 1, 2, and 4.
-   No mask contains an unexpected label according to the expected set.
-   No mask is entirely empty.

**Interpretation**

The observed label values are consistent with the specified BraTS 2018
label convention in the inspection configuration: background 0, NCR/NET
1, edema 2, and enhancing tumour 4.

A missing tumour subregion is not automatically evidence of corruption.
It may reflect a case in which that subregion is absent in the
annotation. The inspection only establishes that the label is absent
from that mask; it does not establish why.

**Limitations**

-   The script checks label values and counts but does not assess
    segmentation quality or clinical correctness.
-   It does not explicitly perform a separate NaN/Inf check on masks.
-   It searches recursively for `_seg.nii` but not `_seg.nii.gz`; files
    using the latter extension would not be included.
-   It does not independently cross-check that every segmentation
    patient ID matches the patient inventory, although the count is 285
    and the geometry report also includes 285 patients.

------------------------------------------------------------------------

## 10. Visual image-mask alignment check

### 10.1 `inspect_visual_alignment.py`

**Purpose**

For three selected patients, the script:

1.  Loads FLAIR and segmentation volumes.
2.  Checks that their array shapes match.
3.  Counts tumour voxels per axial slice.
4.  Selects the axial slice with the largest tumour area.
5.  Rotates the two 2D slices for display.
6.  Displays FLAIR, segmentation, and an overlay.

Selected patients:

-   `Brats18_2013_0_1`
-   `Brats18_2013_2_1`
-   `Brats18_CBICA_AAB_1`

**Output status**

The script uses `matplotlib.pyplot.show()` and does not save a report or
image file. No screenshots of the resulting figures were supplied with
the report files.

Therefore, the script's intended visual procedure is documented, but the
actual visual findings cannot be independently recorded from the
uploaded evidence.

**Important limitation**

The script checks array-shape equality before overlaying. It does not
itself compare affines. The full geometry validation provides the
stronger evidence for spatial geometry compatibility.

------------------------------------------------------------------------

## 11. HGG/LGG mapping investigation

### 11.1 `validate_2013_grade_mapping.py`

**Purpose**

-   Defines hardcoded numeric patient-ID sets for HGG and LGG.
-   Extracts local patient numbers from `Brats18_2013_*` FLAIR
    filenames.
-   Assigns HGG, LGG, or `NOT VERIFIED`.
-   Checks the local numeric IDs against the union of the hardcoded
    reference sets.
-   Writes a patient-level grade mapping CSV.

**Hardcoded mapping in the script**

-   HGG IDs: 2, 3, 4, 5, 7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 22,
    23, 25, 26, 27.
-   LGG IDs: 0, 1, 6, 8, 9, 15, 16, 24, 28, 29.

**Actual output reviewed:** `2013_grade_mapping.csv`

**Measured result**

  Grade assigned by script     Patients
  -------------------------- ----------
  HGG                                20
  LGG                                10
  NOT VERIFIED                        0
  Total                              30

The local numeric IDs cover 0 through 29. The script's comparison
reports no missing IDs and no unexpected IDs.

**Critical limitation**

The grade sets are hardcoded in the script. The supplied script and CSV
do not include the independent authoritative source from which those
grade assignments were obtained. The output verifies that the local IDs
are covered by the script's mapping; it does not independently validate
the clinical grade labels.

Therefore, the 20/10 split should be described as **provisionally mapped
by the supplied hardcoded reference**, not as independently verified
clinical metadata.

No HGG/LGG labels were established for the 167 TCIA-named or 88
CBICA-named patients by these supplied outputs.

------------------------------------------------------------------------

## 12. File-by-file register

### 12.1 Python scripts supplied

  -------------------------------------------------------------------------------------------------
  File                                Work performed /        Output
                                      intended purpose        
  ----------------------------------- ----------------------- -------------------------------------
  `export_patient_ids.py`             Derives patient IDs     `patient_id_inventory.csv`
                                      from top-level FLAIR    
                                      filenames and assigns   
                                      naming-family labels.   

  `export_2013_patient_ids.py`        Extracts the 2013-named `2013_patient_ids.txt`
                                      patient IDs.            

  `inspect_cohort_metadata.py`        Searches selected       `cohort_metadata_inventory.csv`
                                      metadata/document       
                                      extensions and checks   
                                      expected HGG/LGG        
                                      directories.            

  `inspect_tcia_subgroups.py`         Groups TCIA-named       `tcia_patient_inventory.csv`,
                                      patients by parsed      `tcia_subgroup_inventory.csv`
                                      collection identifier.  

  `inspect_nifti_samples.py`          Inspects five NIfTI     `nifti_sample_integrity.csv`
                                      modalities for the      
                                      first three sorted      
                                      patients.               

  `inspect_full_image_integrity.py`   Checks all four MRI     `full_mri_integrity.csv`,
                                      modalities for          `full_mri_integrity_errors.csv`
                                      readability, finite     
                                      values, non-zero        
                                      status, shape, dtype,   
                                      spacing, orientation,   
                                      and intensity           
                                      statistics.             

  `inspect_geometry.py`               Compares four MRI       `full_geometry_validation.csv`,
                                      modalities and          `geometry_incomplete_files.csv`,
                                      segmentation geometry   `geometry_unreadable_files.csv`
                                      against FLAIR for each  
                                      discovered patient.     

  `inspect_segmentation.py`           Checks labels and voxel `segmentation_sample_integrity.csv`
                                      counts for three        
                                      selected 2013 masks.    

  `inspect_all_segmentations.py`      Audits every            `full_segmentation_integrity.csv`
                                      recursively discovered  
                                      `_seg.nii` mask for     
                                      readability, labels,    
                                      empty status, and       
                                      tumour-label presence.  

  `inspect_visual_alignment.py`       Displays FLAIR,         Interactive figures; no saved report
                                      segmentation, and       supplied
                                      overlay for three       
                                      selected patients.      

  `validate_2013_grade_mapping.py`    Applies hardcoded       `2013_grade_mapping.csv`
                                      HGG/LGG numeric-ID sets 
                                      to the local 2013-named 
                                      patients and checks ID  
                                      coverage.               
  -------------------------------------------------------------------------------------------------

### 12.2 Output/report files supplied

  -------------------------------------------------------------------------------------
  File                                  What it contains        Evidence status
  ------------------------------------- ----------------------- -----------------------
  `patient_id_inventory.csv`            285 patient IDs and     Reviewed
                                        naming-family labels.   

  `2013_patient_ids.txt`                List of 30 2013-named   Reviewed
                                        patient IDs.            

  `tcia_patient_inventory.csv`          Patient-level TCIA      Reviewed
                                        collection assignment.  

  `tcia_subgroup_inventory.csv`         Counts for 11 TCIA      Reviewed
                                        collection identifiers, 
                                        totalling 167.          

  `cohort_metadata_inventory.csv`       Two discovered          Reviewed
                                        metadata/document       
                                        files: README and       
                                        requirements.           

  `nifti_sample_integrity.csv`          Sample-level NIfTI      Reviewed
                                        header and voxel checks 
                                        for 15 files.           

  `full_mri_integrity.csv`              Full MRI integrity      Reviewed
                                        statistics for 1,140    
                                        records.                

  `full_mri_integrity_errors.csv`       Error records from the  Reviewed; no data rows
                                        full MRI audit; empty.  

  `geometry_validation.csv`             Small sample geometry   Reviewed
                                        output with 15 PASS     
                                        rows.                   

  `full_geometry_validation.csv`        Full geometry           Reviewed
                                        comparison output with  
                                        1,425 PASS rows.        

  `geometry_incomplete_files.csv`       Incomplete-file records Reviewed; no data rows
                                        from geometry audit;    
                                        empty.                  

  `geometry_unreadable_files.csv`       Unreadable-file records Reviewed; no data rows
                                        from geometry audit;    
                                        empty.                  

  `segmentation_sample_integrity.csv`   Three-mask              Reviewed
                                        label/voxel-count       
                                        sample.                 

  `full_segmentation_integrity.csv`     Full segmentation audit Reviewed
                                        for 285 masks.          

  `2013_grade_mapping.csv`              Hardcoded mapping       Reviewed
                                        result for 30           
                                        2013-named patients.    
  -------------------------------------------------------------------------------------

------------------------------------------------------------------------

## 13. Methodological limitations and interpretation boundaries

The following distinctions should be preserved in the research record.

### 13.1 What is supported by the supplied outputs

-   285 patient IDs were discovered through the top-level FLAIR filename
    search.
-   The naming-family counts are 30 `2013`, 167 `TCIA`, and 88 `CBICA`.
-   1,140 expected MRI records were inspected and marked readable/PASS.
-   All 1,140 MRI records show the same reported shape, spacing, dtype,
    and orientation.
-   285 segmentation files were discovered and marked readable.
-   No unexpected segmentation labels were found relative to
    `{0,1,2,4}`.
-   28 masks lack at least one of the three tumour labels.
-   The full geometry report contains 1,425 PASS rows and no failed
    rows.
-   The metadata scan recorded only README.md and requirements.txt
    within its defined scan scope.
-   The supplied grade-mapping script assigns 20 HGG and 10 LGG labels
    among the 30 2013-named patients.

### 13.2 What is not established

-   That the Kaggle copy is byte-identical to the original BraTS 2018
    distribution.
-   That the dataset's original source archive, upload history, or chain
    of custody is authenticated.
-   That the HGG/LGG assignments are independently supported by
    authoritative metadata.
-   That the 167 TCIA and 88 CBICA patients have verified HGG/LGG
    labels.
-   That the 32767 maxima represent only isolated values or instead
    reflect broad clipping.
-   That visual overlays were reviewed and judged anatomically correct;
    no figure screenshots were supplied.
-   That all possible nested/alternate-extension duplicate or unexpected
    NIfTI files were inventoried by every script.
-   That segmentation masks are clinically correct merely because they
    have expected labels and matching geometry.

### 13.3 Important technical distinction: geometry versus registration

Matching shape, affine, spacing, orientation, and world coordinates is
evidence of consistent NIfTI geometry. It does not prove that the image
content or segmentation is anatomically correct. Nor does it prove the
data are original. Geometry consistency and clinical/semantic validity
are separate questions.

### 13.4 Important technical distinction: missing tumour labels

A mask without label 4 or label 2 is not automatically corrupt. The
absence may be a valid case-specific annotation. These cases should be
retained as observations and not silently altered.

------------------------------------------------------------------------

## 14. Current warnings and pending checks

### Warning 1 --- intensity maximum of 32767

The full MRI report shows 16 volume records with maximum 32767 across
four TCIA patients. The voxel frequency and spatial distribution have
not yet been measured.

**Pending:** execute a read-only stored-voxel investigation for those
four patients and four modalities.

### Warning 2 --- grade mapping evidence

The 2013 grade assignments rely on hardcoded sets. Their independent
reference source is not contained in the supplied files.

**Pending:** identify and document the authoritative reference for those
numeric-ID grade assignments, or leave the grades marked provisional.

### Warning 3 --- source provenance

The source URL is known, but original archive hashes, original
distribution manifest, license/citation provenance, and byte-level
comparison are not available in the supplied evidence.

**Pending:** inspect the Kaggle dataset page and any provider
documentation; seek original archive checksums or a reliable source
manifest if available.

### Warning 4 --- inventory scope

The patient inventory and full MRI audit use top-level FLAIR discovery,
while the sample NIfTI and full segmentation scripts use recursive
searches. Their discovery scopes are not identical.

**Pending:** if strict file-level completeness is required, run a
separate recursive all-NIfTI inventory and reconcile patient IDs,
modality suffixes, duplicate names, and unexpected files.

------------------------------------------------------------------------

## 15. Overall provisional suitability assessment

**Current assessment: technically promising, but final suitability is
pending.**

The uploaded reports provide strong evidence of readable MRI volumes,
consistent geometry, and segmentation label values that match the
configured BraTS 2018 label set. They also show a patient inventory of
285 and 285 readable segmentation masks.

However, the following prevent a final declaration of authenticated and
fully suitable original BraTS 2018 data:

1.  Third-party Kaggle provenance is not independently authenticated.
2.  The four-patient intensity-ceiling observation has not been
    resolved.
3.  HGG/LGG mapping has not been independently substantiated.
4.  The inventory scripts have different search scopes and do not
    constitute a complete duplicate/unexpected-file audit.

**Do not describe the dataset as officially authenticated.** A
defensible description at this stage is:

> A third-party Kaggle dataset labelled BraTS 2018, containing 285
> FLAIR-discovered patient IDs and passing the supplied full MRI
> readability and image-mask geometry checks. Segmentation labels are
> consistent with the expected `{0,1,2,4}` set. Original-source
> authenticity remains unverified, and intensity-ceiling and
> cohort-metadata questions remain open.

------------------------------------------------------------------------

## 16. Exact scripts and commands executed

The supplied scripts contain the following Windows dataset root:

``` powershell
D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG
```

The scripts write reports to a relative directory named
`inspection_reports`, so the actual output location depends on the
terminal's current working directory when the script is run.

The supplied Python scripts are:

``` text
export_patient_ids.py
export_2013_patient_ids.py
inspect_cohort_metadata.py
inspect_tcia_subgroups.py
inspect_nifti_samples.py
inspect_full_image_integrity.py
inspect_geometry.py
inspect_segmentation.py
inspect_all_segmentations.py
inspect_visual_alignment.py
validate_2013_grade_mapping.py
```

**Execution-history qualification:** the scripts and their output files
were supplied, and the output contents were inspected for this report.
The original terminal command history was not supplied. Consequently,
the exact commands previously typed by the researcher are **NOT
VERIFIED**. The intended invocation pattern is:

``` powershell
python export_patient_ids.py
python export_2013_patient_ids.py
python inspect_cohort_metadata.py
python inspect_tcia_subgroups.py
python inspect_nifti_samples.py
python inspect_full_image_integrity.py
python inspect_geometry.py
python inspect_segmentation.py
python inspect_all_segmentations.py
python inspect_visual_alignment.py
python validate_2013_grade_mapping.py
```

These are the corresponding script invocation commands, not a claim that
the command history has been independently captured.

------------------------------------------------------------------------

## 17. Next actions in controlled order

1.  Run the intensity-ceiling investigation for the 16 MRI volumes
    across the four identified TCIA patients.
2.  Review the resulting voxel counts, percentages, and spatial
    concentration before deciding whether clipping is plausible.
3.  Establish the source of the hardcoded HGG/LGG reference mapping or
    mark it unverified.
4.  Inspect the Kaggle provider's documentation, license/citation
    statement, and available provenance information.
5.  If necessary, run a recursive file inventory to reconcile all NIfTI
    files and detect duplicate/ambiguous filenames.
6.  Only after these checks, issue the final dataset suitability verdict
    and prepare the final project handoff.

No model training, resampling, preprocessing, label remapping, or
modification of the original dataset is part of the completed work
documented here.

------------------------------------------------------------------------

## 18. Main-project continuation handoff

This section is designed to be copied into the main project
conversation.

### Dataset

-   Source URL:
    <https://www.kaggle.com/datasets/vahidehghobadi/brats2018/data>
-   Provider/uploader context: Vahideh Ghobadi
-   Claimed version: BraTS 2018
-   Original official authenticity: **NOT VERIFIED**
-   Local root used by scripts:
    `D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG`

### Patient inventory

-   Total FLAIR-discovered patient IDs: 285
-   `2013` naming family: 30
-   `TCIA` naming family: 167
-   `CBICA` naming family: 88
-   HGG/LGG: 20/10 provisionally mapped for the 2013-named group only;
    mapping source not independently verified.
-   HGG/LGG labels for TCIA and CBICA: **NOT VERIFIED**

### Modality and NIfTI checks

-   Four MRI modalities inspected: FLAIR, T1, T1ce, T2.
-   Expected MRI records: 1,140.
-   Readable: 1,140.
-   NaN-containing volumes: 0.
-   Inf-containing volumes: 0.
-   Entirely zero MRI volumes: 0.
-   Reported shape: `(240, 240, 155)`.
-   Reported spacing: `(1.0, 1.0, 1.0)` mm.
-   Reported dtype: `int16`.
-   Reported orientation: `('L','P','S')`.
-   All 1,140 MRI records marked PASS by the supplied script.

### Geometry

-   Five-file geometry comparisons per patient: FLAIR, T1, T1ce, T2,
    segmentation.
-   Total records: 1,425, including 285 FLAIR self-comparisons.
-   PASS: 1,425.
-   FAIL: 0.
-   Maximum affine difference: 0.
-   Maximum selected-corner world-coordinate difference: 0.
-   Incomplete-file records: 0.
-   Unreadable-file records: 0.

### Segmentation

-   Masks discovered: 285.
-   Readable: 285.
-   Unexpected-label masks: 0.
-   Empty masks: 0.
-   Label set `{0,1,2,4}`: 257 masks.
-   Label set `{0,1,2}`: 27 masks (label 4 absent).
-   Label set `{0,1,4}`: 1 mask (label 2 absent).
-   Label 3 was not observed.
-   No labels were remapped.

### Warnings and pending items

-   16 MRI modality records across four TCIA patients have a reported
    maximum of 32767.
-   Count/percentage/spatial distribution of voxels equal to 32767:
    **NOT VERIFIED**.
-   Hardcoded 2013 HGG/LGG mapping source: **NOT VERIFIED**.
-   TCIA/CBICA HGG/LGG: **NOT VERIFIED**.
-   Original Kaggle archive checksum and official provenance: **NOT
    VERIFIED**.
-   Visual alignment screenshots/results: **NOT VERIFIED**.
-   Complete recursive all-NIfTI duplicate/extra-file reconciliation:
    **NOT VERIFIED**.

### Scripts supplied

The 11 script filenames are listed in Section 12.1.

### Reports supplied

The 15 report/output filenames are listed in Section 12.2.

### Current verdict

**Provisional: technically promising, but final suitability pending.**
The data passed the supplied MRI readability and geometry checks and the
segmentation label-set audit. Do not claim official authenticity until
provenance is established. Resolve the intensity-ceiling observation and
grade-mapping evidence before issuing a final research suitability
statement.

------------------------------------------------------------------------

**End of interim inspection report.**
