from opensearch_utils import get_client, get_model_id, DENSE_MODEL_NAME, SPARSE_MODEL_NAME, RERANK_MODEL_NAME


def create_hybrid_pipeline(client):
    client.transport.perform_request("PUT", "/_search/pipeline/hybrid-pipeline", body={
        "description": "Combine text and vector scores 50/50",
        "phase_results_processors": [{
            "normalization-processor": {
                "normalization": {"technique": "min_max"},
                "combination": {
                    "technique": "arithmetic_mean",
                    "parameters": {"weights": [0.5, 0.5]}  
                }
            }
        }]
    })

def create_rrf_pipeline(client):
    client.transport.perform_request("PUT", "/_search/pipeline/rrf-pipeline", body={
        "description": "Blend text and vector results by rank (RRF)",
        "phase_results_processors": [{
            "score-ranker-processor": {
                "combination": {"technique": "rrf"}
            }
        }]
    })

def create_hybrid_explain_pipeline(client):
    client.transport.perform_request("PUT", "/_search/pipeline/hybrid-explain-pipeline", body={
        "description": "Hybrid 50/50 with score explanation",
        "phase_results_processors": [{
            "normalization-processor": {
                "normalization": {"technique": "min_max"},
                "combination": {
                    "technique": "arithmetic_mean",
                    "parameters": {"weights": [0.5, 0.5]}  # order matches hybrid_query
                }
            }
        }],
        "response_processors": [{"hybrid_score_explanation": {}}]
    })

def create_embedding_pipeline(client):
    client.transport.perform_request("PUT", "/_ingest/pipeline/wands-embedding-pipeline", body={
        "description": "Dense + sparse embedding of name + class",
        "processors": [
            {"text_embedding": {"model_id": get_model_id(client, DENSE_MODEL_NAME),
                                "field_map": {"name_class_text": "name_class_vector"}}},
            {"sparse_encoding": {"model_id": get_model_id(client, SPARSE_MODEL_NAME),
                                 "field_map": {"name_class_text": "name_class_sparse"}}},
        ],
    })

def create_rerank_pipeline(client):
    client.transport.perform_request("PUT", "/_search/pipeline/rerank-pipeline", body={
        "description": "Rerank with a cross-encoder",
        "response_processors": [{
            "rerank": {
                "ml_opensearch": {"model_id": get_model_id(client, RERANK_MODEL_NAME)},
                "context": {"document_fields": ["product_name"]}
            }
        }]
    })

def create_hybrid_rerank_pipeline(client):
    client.transport.perform_request("PUT", "/_search/pipeline/hybrid-rerank-pipeline", body={
        "description": "Hybrid normalization, then rerank",
        "phase_results_processors": [{
            "normalization-processor": {
                "normalization": {"technique": "min_max"},
                "combination": {
                    "technique": "arithmetic_mean",
                    "parameters": {"weights": [0.5, 0.5]}
                }
            }
        }],
        "response_processors": [{
            "rerank": {
                "ml_opensearch": {"model_id": get_model_id(client, RERANK_MODEL_NAME)},
                "context": {"document_fields": ["product_name"]}
            }
        }]
    })


def create_all_pipelines(client):
    create_embedding_pipeline(client)
    create_hybrid_pipeline(client)
    create_rrf_pipeline(client)
    create_hybrid_explain_pipeline(client)
    create_rerank_pipeline(client)
    create_hybrid_rerank_pipeline(client)
    

if __name__ == "__main__":
    create_all_pipelines(get_client())
    print("Pipelines created")