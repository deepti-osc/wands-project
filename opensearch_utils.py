from opensearchpy import OpenSearch

DENSE_MODEL_NAME = "huggingface/sentence-transformers/all-MiniLM-L6-v2"
RERANK_MODEL_NAME = "huggingface/cross-encoders/ms-marco-MiniLM-L-12-v2"
SPARSE_MODEL_NAME = "amazon/neural-sparse/opensearch-neural-sparse-encoding-v1"

def get_client():
    """Return an OpenSearch client connected to localhost:9200."""
    return OpenSearch(hosts=[{"host": "localhost", "port": 9200}], use_ssl=False)

def get_model_id(client, name):
    """Look up the ID of a deployed ML model by its name.

    Args:
        client: OpenSearch client.
        name: Model name as registered, e.g. DENSE_MODEL_NAME.

    Returns:
        The model ID string.

    Raises:
        ValueError: If no deployed model has that name.
    """
    resp = client.transport.perform_request("POST", "/_plugins/_ml/models/_search", body={
        "query": {"bool": {"must": [
            {"term": {"name.keyword": name}},
            {"term": {"model_state": "DEPLOYED"}}
        ]}},
        "size": 1
    })
    hits = resp["hits"]["hits"]
    if not hits:
        raise ValueError(f"No deployed model named {name}")
    return hits[0]["_id"]

def lexical_query(query_text):
    return {"bool": {
        "must": [{"multi_match": {"query": query_text,
                  "fields": ["product_name^3", "product_description", "features_parsed^1.2", "product_class^2"],
                  "type": "most_fields"}}],
        "should": [{"match_phrase": {"product_name": {"query": query_text, "boost": 3}}}]}}

def vector_query(query_text, model_id, k=10):
    return {"neural": {"name_class_vector": {"query_text": query_text, "model_id": model_id, "k": k}}}

def hybrid_query(query_text, model_id, k=10):
    return {"hybrid": {"queries": [lexical_query(query_text), vector_query(query_text, model_id, k)]}}

def sparse_query(query_text, sparse_model_id):
    return {"neural_sparse": {"name_class_sparse": {"query_text": query_text, "model_id": sparse_model_id}}}

def hybrid_lex_sparse_query (query_text, sparse_model_id):
    return {"hybrid": {"queries": [lexical_query(query_text), sparse_query(query_text, sparse_model_id)]}}

def hybrid_vec_sparse_query(query_text, model_id, sparse_model_id, k=50):
    return {"hybrid": {"queries": [vector_query(query_text, model_id, k),
                                   sparse_query(query_text, sparse_model_id)]}}

def search(client, query, pipeline=None, size=10, rerank_text=None, explain=False):
    body = {"size": size, "query": query}
    if rerank_text:
        body["ext"] = {"rerank": {"query_context": {"query_text": rerank_text}}}
    params = {"search_pipeline": pipeline} if pipeline else {}
    if explain:
        params["explain"] = "true"
    resp = client.search(index="wands-products", body=body, params=params)
    return resp["hits"]["hits"]