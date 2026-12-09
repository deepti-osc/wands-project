# wands-project

Exploring product search on the [WANDS](https://github.com/wayfair/WANDS) dataset with OpenSearch: lexical, dense vector, hybrid, sparse, cross-encoder reranking, and LLM as a judge.

## Dataset

This repo doesn't include the WANDS dataset (~92 MB). Clone it into a `WANDS/` folder at the project root (already gitignored):

```
git clone https://github.com/wayfair/WANDS.git
```

## Setup

```
python -m venv .venv
source .venv/bin/activate
pip install pandas numpy scipy scikit-learn matplotlib opensearch-py sentence-transformers ollama jupyter
```

Start OpenSearch (3.7, single node, 2 GB heap):

```
docker compose up -d
```

Then build everything, in this order:

```
python setup_models.py      # register and deploy the dense, sparse and rerank models
python setup_pipelines.py   # ingest, hybrid, RRF, explain and rerank pipelines
python load_data.py         # create the index and load products with embeddings
```

The LLM judge needs [Ollama](https://ollama.com) running with `qwen3.8:27b` pulled.

## Experiments

| Notebook | What it covers |
|---|---|
| `lexical_search.ipynb` | Analyzer, synonyms, multi-field matching and boosting |
| `vector_search.ipynb` | Dense search with all-MiniLM-L6-v2 |
| `hybrid_search.ipynb` | Lexical + vector with min_max normalization and RRF |
| `Reranking_experiment.ipynb` | Cross-encoder reranking (ms-marco-MiniLM-L-12-v2) |
| `sparse_neural_search.ipynb` | Neural sparse search, alone and combined with lexical and vector |
| `llms_as_judge.ipynb` | LLM relevance judgments for unjudged results |

## Code

| File | Purpose |
|---|---|
| `opensearch_utils.py` | Client, query builders, search |
| `eval_utils.py` | NDCG, precision, RBO, saving results |
| `data_loader.py` | Loads WANDS queries, products and labels |
| `llm_judge.py` | LLM judge prompt and call |

## Labels

`labels_updated_v3.csv` is the label set used for evaluation: the original WANDS human labels plus LLM judgments for results the human labels didn't cover.