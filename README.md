# Text sentiment and leaf-condition classification

Practical Machine Learning joint project, MSc Applied AI, South East Technological University.

**Md Ismail Hossain** · C00328703  
**A.S.S.M.Q-E-Elahy** · C00329379

Two controlled comparisons. One factor changes at a time. Validation chooses the setting. The test set is scored once. Seed 42.

| Task | Chosen result | Test macro F1 |
| --- | --- | ---: |
| Sentiment, 1,998 tweets | IDF with L2 logistic regression | 0.806 |
| Leaves, 420 images | EfficientNet-B0, frozen ImageNet trunk | 0.932 |
| Leaves, same split | Custom CNN trained from scratch | 0.930 |

The pretrained leaf models keep the ImageNet trunk frozen. Full fine-tuning did not fit in the memory used here. Raspberry Pi Camera Module photographs are scored separately, with no retraining. The report states those figures.

## What is in this repository

| Path | Contents |
| --- | --- |
| [`sentiment_analysis.ipynb`](sentiment_analysis.ipynb) | Twitter sentiment: cleaning, representations, classifiers, the text CNN, and pruning |
| [`ImageProcessing/PML_02_Plant_Vision_CNN_vs_ResNet.ipynb`](ImageProcessing/PML_02_Plant_Vision_CNN_vs_ResNet.ipynb) | Leaf classification: data, hidden activation, depth, batch size, and frozen ImageNet models |
| [`ImageProcessing/image_dataset_links.txt`](ImageProcessing/image_dataset_links.txt) | Where the leaf images come from. The downloads are too large for GitHub |
| [`overleaf/final_report.pdf`](overleaf/final_report.pdf) | IEEE report |
| [`overleaf/final_report.tex`](overleaf/final_report.tex) | Report source |
| [`presentation/PML_presentation.pptx`](presentation/PML_presentation.pptx) | Slides |
| [`presentation/reading_notes.pdf`](presentation/reading_notes.pdf) | Spoken script for slides 5–12 |
| [`presentation/ScreenRecording/`](presentation/ScreenRecording) | Recordings: slides 5–9, then slides 10–12 |

## Sentiment

The corpus is the module-supplied Twitter collection. The training pool has 399,000 positive and 399,000 negative tweets. The notebook draws 50,000 per class with seed 42, holds out 10,000 for validation, and scores the full test files: 1,000 positive and 998 negative.

Cleaning is kept separate from vectorisation. Stopwords stay, because words such as *not* carry the label. Sparse models use unigrams and bigrams, at most 20,000 features. The text CNN uses filter widths 3, 4, and 5. GloVe is a pretrained table of Twitter word vectors used inside that CNN. It is not a separate classifier.

The tweet zip is not in this repository. Place `Sentiment Analysis Twitter.zip` in the parent `jointProject` folder before running the notebook.

## Leaves

Four classes: Healthy, Yellowing, Wilting, and Damaged. The collection was indicated by Libor Zachoval.

- Wilting: soybean field plots, Zenodo [10.5281/zenodo.8256382](https://doi.org/10.5281/zenodo.8256382), expert levels 2–4, CC BY 4.0
- Healthy, Yellowing, and Damaged: PlantVillage, from the Hugging Face redistribution [`BrandonFors/Plant-Diseases-PlantVillage-Dataset`](https://huggingface.co/datasets/BrandonFors/Plant-Diseases-PlantVillage-Dataset), CC BY-SA 3.0

Each class is capped at 700 images and split 70/15/15 before augmentation. The downloaded folders are about 670 MB for the Zenodo record and about 139 MB each for the split and the raw pool. GitHub rejects a file over 100 MB, so those folders are not in this repository. Links and the local paths are in [`ImageProcessing/image_dataset_links.txt`](ImageProcessing/image_dataset_links.txt).

ImageNet photographs are not downloaded. The pretrained models use the published weight checkpoints only.

## Run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook sentiment_analysis.ipynb
```

Open the leaf notebook from `ImageProcessing/`. The first sentiment run downloads the pretrained GloVe Twitter vectors. The first leaf run downloads the plant images when the local split is not already on disk.
