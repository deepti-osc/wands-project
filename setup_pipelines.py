from opensearch_utils import get_client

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

def create_all_pipelines(client):
    create_hybrid_pipeline(client)
    create_rrf_pipeline(client)
    create_hybrid_explain_pipeline(client)

if __name__ == "__main__":
    create_all_pipelines(get_client())
    print("Pipelines created")