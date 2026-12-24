# MoyoAI: Shona--English Emotion Classification

**Research in low-resource African-language natural language processing
(NLP).**

MoyoAI is an NLP research project investigating emotion classification
in Shona, English and Shona--English code-switched text. The work
explores the adaptation of multilingual transformer models to language
settings that remain underrepresented in mainstream NLP research.

The research uses **XLM-RoBERTa** for text representation and
classification, explores **Low-Rank Adaptation (LoRA)** for
parameter-efficient fine-tuning, and applies **SHAP** to investigate
model predictions.

> **Research areas:** African-language NLP · Low-resource languages ·
> Code-switching · Emotion classification · Explainable AI

------------------------------------------------------------------------

## Research background

People communicate across languages and frequently move between
languages within the same sentence or conversation. This is particularly
relevant in multilingual communities, where code-switching is a natural
part of everyday communication.

However, NLP systems are often developed and evaluated using data from
high-resource languages. This can limit their ability to represent local
linguistic patterns, spelling variation and culturally specific
expressions.

MoyoAI investigates these challenges through emotion classification
involving Shona, English and mixed Shona--English text. The aim is to
contribute research and practical evidence towards more inclusive
language technologies for African communities.

## Research objectives

The project investigates how multilingual transformer models can be
adapted to emotion classification in a low-resource, code-switched
language setting.

Its objectives include:

1.  Exploring emotion classification across Shona, English and
    Shona--English text.
2.  Adapting XLM-RoBERTa to the target classification task.
3.  Investigating parameter-efficient fine-tuning using LoRA.
4.  Evaluating model performance using multiple classification metrics.
5.  Applying explainability methods to examine features that influence
    model predictions.
6.  Identifying challenges and opportunities for further
    African-language NLP research.

## Research questions

-   How effectively can a multilingual transformer classify emotions in
    Shona, English and Shona--English code-switched text?
-   What challenges arise when processing low-resource and code-switched
    language data?
-   How does fine-tuning affect model performance on the target task?
-   How can explainability methods support the analysis of model
    behaviour?

## Dataset

The research used a dataset of approximately **14,252 records** for the
emotion-classification experiments.

The dataset was prepared for supervised learning. Its use and any
potential redistribution must remain consistent with the relevant
research ethics, consent, privacy and data-ownership requirements.

**The repository should not contain raw personal or sensitive records
unless their public release has been explicitly authorised.** Where the
underlying data cannot be shared, dataset documentation and permitted
reproducibility materials should be provided instead.

## Methodology

The research workflow covers data preparation, model adaptation,
evaluation and explainability.

### Model architecture

The project uses **XLM-RoBERTa**, a multilingual transformer model, as
the foundation for the emotion-classification task.

### Fine-tuning

The model is adapted to the target task through supervised fine-tuning.
**LoRA** is explored as a parameter-efficient approach to model
adaptation.

### Evaluation

Model performance is assessed using appropriate classification measures,
including:

-   Accuracy
-   Precision
-   Recall
-   F1-score
-   ROC-AUC, where applicable

Using multiple metrics is important because accuracy alone may not
reveal weaknesses in minority classes or uneven class performance.

### Explainability

**SHAP** is used to investigate the contribution of input features to
model predictions. This provides an additional way to examine model
behaviour beyond aggregate evaluation scores.

## Results

The project includes experimental evaluation of the fine-tuned model.
The detailed results, metric definitions and experimental conditions
should be reported alongside the relevant code or research
documentation.

When publishing results, distinguish clearly between:

-   Training, validation and test performance.
-   Overall metrics and class-level metrics.
-   Results from different model configurations.
-   Experimental findings and claims about real-world performance.

Reported model performance should be interpreted in the context of the
dataset and evaluation design. It does not establish clinical validity
or diagnostic capability.

## Technology

  Area                       Tools and methods
  -------------------------- ---------------------------
  Programming                Python
  Deep learning              PyTorch
  NLP                        Hugging Face Transformers
  Multilingual model         XLM-RoBERTa
  Fine-tuning                LoRA / PEFT
  Evaluation                 Scikit-learn
  Explainability             SHAP
  API and application work   FastAPI, Streamlit

The exact dependencies and versions used for each experiment should be
recorded in the repository.

## Repository contents

The repository contains the implementation and supporting research
materials made available by the author. The structure below is a guide
to the intended organisation; consult the actual files in the repository
for the current implementation.

``` text
moyoai-shona-english-emotion-classification/
├── README.md
├── requirements.txt
├── data/
│   └── README.md
├── notebooks/
├── src/
│   ├── preprocessing/
│   ├── training/
│   ├── evaluation/
│   └── explainability/
├── models/
├── results/
└── docs/
```

Only retain entries in this tree that correspond to folders and files
actually present in the repository.

## Getting started

### 1. Clone the repository

``` bash
git clone https://github.com/robertchonge/moyoai-shona-english-emotion-classification.git
cd moyoai-shona-english-emotion-classification
```

### 2. Create a virtual environment

``` bash
python -m venv .venv
```

Activate it:

**Windows**

``` bash
.venv\Scripts\activate
```

**Linux / macOS**

``` bash
source .venv/bin/activate
```

### 3. Install dependencies

If a `requirements.txt` file is included:

``` bash
pip install -r requirements.txt
```

Follow the instructions in the notebooks or source-code documentation to
run the available experiments. Model training may require substantial
memory and compute resources.

## Reproducibility

For reproducible experiments, document the following wherever
applicable:

-   Dataset source, provenance and permitted use.
-   Preprocessing and text-normalisation procedures.
-   Training, validation and test split methodology.
-   Pretrained model checkpoint.
-   Fine-tuning configuration and hyperparameters.
-   Random seeds and software versions.
-   Evaluation metrics and class-level results.
-   Hardware and computational requirements.

Do not describe an experiment as reproducible unless the necessary code,
configuration and permitted data or data-access instructions are
available.

## Limitations and responsible use

MoyoAI is an academic research project. It is not a clinically validated
mental-health diagnostic system and must not be used as a substitute for
professional assessment or care.

Emotion is context-dependent and can be difficult to infer from short
text. Performance may be affected by code-switching, dialectal
variation, spelling differences, ambiguity, class imbalance and
limitations in the available training data.

A model prediction should not be treated as definitive evidence of an
individual's emotional state or mental-health condition. Any future
application in a health-related setting would require appropriate
safeguards, privacy protections, human oversight and validation with
relevant communities and qualified professionals.

Researchers reusing this work should respect data permissions, community
expectations and the ethical implications of collecting, processing and
publishing language data.

## Future research

Potential directions include:

-   Expanding high-quality Shona NLP resources.
-   Evaluating performance across Shona varieties and dialects.
-   Improving classification of code-switched text.
-   Investigating minority-class performance and class imbalance.
-   Comparing multilingual transformer architectures.
-   Developing evaluation benchmarks for African-language NLP.
-   Working with native speakers and language specialists to assess
    linguistic quality.
-   Studying responsible applications of language technology in
    community-support settings.

## Citation

If you use this work, please cite the archived research release once its
Zenodo record and DOI are available.

**Zenodo DOI:** Add the DOI for the published record here.

A `CITATION.cff` file can also be added to the repository to provide
GitHub's "Cite this repository" functionality.

## Author

**Robert Chonge**\
BSc (Hons) Data Science and Systems, First Class Honours\
University of Zimbabwe

Research interests: Natural Language Processing, African-language
technologies, low-resource NLP, machine learning, explainable AI and
responsible AI.

-   GitHub: https://github.com/robertchonge
-   LinkedIn: https://www.linkedin.com/in/robertchonge-226215230/
-   Portfolio: https://chonge-ai-builds.base44.app

## Acknowledgements

MoyoAI grew out of academic research and practical experimentation into
the application of machine learning and NLP to underrepresented language
settings. The project is motivated by the need for language technologies
that better reflect the linguistic realities of African communities.

## License

Add a license only after confirming that you have the right to license
the code and that its terms are compatible with the datasets, model
components and third-party materials used. Dataset and model licences
may differ from the software licence.
