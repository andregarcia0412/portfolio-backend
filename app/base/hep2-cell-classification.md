# HEp-2 Cell Classification

## Quick facts

- **What it is:** a deep-learning classifier that recognises autoantibody fluorescence patterns in images of HEp-2 cells, a test used to screen for autoimmune diseases.
- **Context:** voluntary undergraduate research (Iniciação Científica Voluntária) at UNIFOR (Universidade de Fortaleza), Centre of Technological Sciences.
- **Code author:** André Paiva Garcia.
- **Article:** "Classificação de padrões em células HEp-2 com DenseNet121: avaliação por classe" (Pattern classification in HEp-2 cells with DenseNet121: per-class evaluation), written in Portuguese and **published** in the proceedings of the **XXXII Encontro de Iniciação à Pesquisa** (32nd Research Initiation Meeting) of UNIFOR, held 19–23 October 2026 in Fortaleza, Brazil (ISSN 1808-8449).
- **Article authors:** André Paiva Garcia (first author), Ágatha Ferreira Sales de Castro and Felipe Cassiano Barbosa (voluntary undergraduate researchers), and Professor Belmondo Rodrigues Aragão Junior (supervisor). All are from UNIFOR.
- **Year:** 2026.
- **Main technologies:** Python 3.13, PyTorch, torchvision, DenseNet121 (transfer learning), scikit-learn, grad-cam, uv.
- **Headline result:** 94.37% accuracy and 94.15% macro-F1 on 2,041 test cells.
- **Repository:** https://github.com/andregarcia0412/HEp-2-cell-classification

## Summary

The HEp-2 indirect immunofluorescence test (in Brazil called FAN, "fator antinuclear"; in English ANA, antinuclear antibody test) is the standard screening test for autoantibodies in systemic autoimmune diseases such as lupus and systemic sclerosis. A specialist looks at HEp-2 cells under a fluorescence microscope and reports a **fluorescence pattern**. That pattern decides which confirmatory tests the patient will do next. Reading it by eye is manual and subjective, so different readers can disagree, which makes it a natural target for automatic image classification.

This project trains a convolutional neural network (DenseNet121) to classify six patterns, and its main contribution is **how the model is evaluated**. Instead of reporting only one aggregate number such as accuracy, it analyses performance **per class** and reads the model's errors in clinical terms. The thesis of the article is that, for a clinical classifier, aggregate metrics are not enough, because different errors have different clinical consequences.

## Dataset

- Public **I3A HEp-2 cell-level dataset**, obtained from the Genius-Society/HEp2 repository on Hugging Face (MIT licence).
- **13,596 cell images**, 78 × 78 pixels, segmented interphase cells, from 83 specimen images.
- **Six classes:** Centromere, Golgi, Homogeneous, Nuclear Membrane (NuMem), Nucleolar and Speckled.
- The six dataset labels were **manually mapped** to the pattern groups that a Brazilian laboratory actually reports (the competent level of the Brazilian consensus) and to their **ICAP** codes (International Consensus on ANA Patterns), so that each class has a clinical meaning:

| Dataset label | Reported pattern | ICAP code(s) | Cells |
|---|---|---|---|
| Centromere | Centromere | AC-3 | 2,741 |
| Golgi | Polar / Golgi-like cytoplasmic speckled | AC-22 | 724 |
| Homogeneous | Near-homogeneous to homogeneous nuclear | AC-1 / BAC-3 / AC-29 | 2,494 |
| NuMem | Nuclear membrane | AC-11 / AC-12 | 2,208 |
| Nucleolar | Nucleolar | AC-8 / AC-9 / AC-10 / BAC-1 | 2,598 |
| Speckled | Nuclear speckled | AC-4 / AC-31 / BAC-2 / AC-5 / BAC-4 | 2,831 |

The classes are imbalanced (about 3.9 to 1 between the largest and the smallest).

## How it works

### Pipeline

1. **Data split** (`datasets/splits.py`) — a "block split": per class, the images are sorted by their numeric id, cut into 20 contiguous blocks, and the blocks are dealt 14 / 3 / 3 to train / validation / test. Result: 9,517 training, 2,038 validation and 2,041 test cells.
2. **Dataset** (`datasets/lupus_dataset.py`) — a simple PyTorch Dataset over image paths and labels.
3. **Transforms** (`transforms/transforms.py`) — preprocessing and data augmentation.
4. **Model** (`models/densenet121.py`) — ImageNet-pretrained DenseNet121 with a new 6-class head.
5. **Training** (`training/train.py`) and **evaluation** (`training/evaluate.py`).
6. Analysis scripts: `per_class_eval.py` (per-class report, confusion counts, confidence), `plot_confusion_counts.py` (confusion matrix figure) and `gradcam.py` (Grad-CAM heatmaps).

### Why a block split instead of a random split

The 13,596 cells come from only 83 specimen images, so cells from the same slide share illumination, staining and capture settings. A random split would put sibling cells in both training and test sets, and the test score would partly measure recognition of the slide instead of the pattern (data leakage). The dataset has no specimen ids, but the file numbering follows the acquisition order, so keeping contiguous blocks together keeps most sibling cells in the same partition.

### Preprocessing and augmentation

Fluorescence cell images have no natural orientation and no meaningful colour, so the augmentations were chosen to match that:

- Convert to grayscale and repeat the channel three times (DenseNet expects 3 channels), then normalise with ImageNet statistics.
- **Pad to square** with reflection padding before resizing, so the cell shape is not distorted.
- **Full 0–360° rotation** with a reflected margin and a centre crop, so rotation leaves no black corners (custom transform `RandomRotationReflect`). An alternative 8-orientation transform (`RandomDihedral`) is also available.
- Small random translation and scaling, brightness and contrast jitter, and random erasing.
- Images are resized to 224 × 224, the input size of DenseNet121.
- The test transform is the same chain without the random steps.

### Model and training

- **DenseNet121** pretrained on ImageNet, with the final layer replaced by a 6-class linear layer. The whole network is fine-tuned.
- **Optimiser:** AdamW with weight decay 1e-4 and **discriminative learning rates** — 1e-3 for the new head and 1e-4 for the pretrained backbone, in the same optimiser.
- **Learning-rate schedule:** cosine annealing.
- **Loss:** cross-entropy with **inverse-frequency class weights** (computed only from the training set) to handle class imbalance, plus **label smoothing** of 0.1.
- Batch size 32, up to 40 epochs, **early stopping** with patience 10 based on **validation macro-F1** (so the saved model is the one that treats all classes equally well).
- **Mixed-precision training** (AMP) on GPU, fixed random seed 42 for reproducibility, and the best checkpoint is saved at every improvement. Training can be interrupted with Ctrl-C and still proceeds to evaluation with the best checkpoint.
- Metrics: accuracy, macro-F1 and **mean class accuracy** (balanced accuracy).

## Results

On the 2,041-cell test set:

- **Accuracy:** 94.37%
- **Macro-F1:** 94.15%
- **Mean class accuracy:** 94.21%

The three metrics are very close, which shows that the class weighting worked and the result is not carried only by the most frequent classes.

Per-class results:

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Centromere | 95.57% | 99.76% | 97.62% |
| Golgi | 93.33% | 90.74% | 92.02% |
| Homogeneous | 91.38% | 98.93% | 95.01% |
| Nuclear membrane | 99.38% | 97.58% | 98.48% |
| Nucleolar | 89.04% | 97.95% | 93.28% |
| Speckled | 98.56% | 80.28% | 88.49% |

Key findings:

- Per-class F1 ranges from **88.49% (speckled)** to **98.48% (nuclear membrane)**.
- Of the 115 errors, **84 come from cells whose true class is speckled** (34 predicted as nucleolar, 31 as homogeneous, 16 as centromere).
- The same difficulty order (speckled and Golgi hardest, centromere easiest) had already been reported for the best methods of the original I3A contest, which used hand-crafted features. Seeing it again with a modern CNN suggests the difficulty comes from the cells' morphology, not from the algorithm.
- The model is more confident when it is right (average confidence 0.847) than when it is wrong (0.624). This gap suggests a **rejection threshold**: low-confidence cells could be sent to a human reader.

## Clinical reading of the errors

The article reads the confusion matrix against the clinical decision tree of the ANA test:

- **Speckled → homogeneous (31 cells):** a "convergent" error. Both patterns point the investigation toward lupus and share part of the confirmatory tests, so the patient's path changes only partly.
- **Speckled → nucleolar (34) and speckled → centromere (16):** "redirecting" errors. Both point toward systemic sclerosis, whose confirmatory tests are different, so the investigation goes in another direction.
- **Centromere is the most costly mistake**, because the AC-3 pattern supports a diagnostic suspicion on its own, without an additional confirmatory test.
- **Golgi → nucleolar (10 cells):** moves a finding of low clinical relevance into a category that triggers further investigation.

Every one of these errors lowers accuracy by the same amount, but their clinical cost is very different. That is the article's conclusion: **per-class reporting is a requirement of evaluation, not an optional detail**.

## Interpretability with Grad-CAM

Grad-CAM heatmaps (on the last normalisation layer of DenseNet) show that the model's attention concentrates on the cell body and not on the background, which is evidence that the model is not using a background shortcut. The article also notes that a heatmap shows where the model looked, but does not reveal whether the prediction is wrong.

## Scope stated in the article

The article presents the work as a research classifier, not a clinical tool. It describes generalisation within one image acquisition batch, evaluates individual cells (a lab report is issued per patient specimen), and proposes as future work: covering negative, mitotic and mixed patterns, evaluating at specimen level and on other equipment, and using prediction confidence to refer uncertain cases to a human.

## Skills demonstrated

Scientific research and writing, medical image classification, transfer learning with PyTorch, custom data augmentation, handling class imbalance, careful train/test splitting to avoid data leakage, per-class evaluation and error analysis, model interpretability (Grad-CAM), and reproducible experiments.

## How to cite (ABNT)

GARCIA, A. P.; CASTRO, Á. F. S. de; BARBOSA, F. C.; ARAGÃO JUNIOR, B. R. Classificação de padrões em células HEp-2 com DenseNet121: avaliação por classe. In: ENCONTRO DE INICIAÇÃO À PESQUISA, 32., 2026, Fortaleza. Anais [...]. Fortaleza: Universidade de Fortaleza, 2026. ISSN 1808-8449.

## Links

- Repository: https://github.com/andregarcia0412/HEp-2-cell-classification
- Full article (PDF): https://andregarcia.dev.br/pdfs/CLASSIFICACAO%20DE%20PADROES%20EM%20CELULAS%20HEP2%20COM%20DENSENET121.pdf
- Dataset (Hugging Face): https://huggingface.co/datasets/Genius-Society/HEp2
