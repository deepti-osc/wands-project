import time
from opensearch_utils import get_client, get_model_id, DENSE_MODEL_NAME, SPARSE_MODEL_NAME, RERANK_MODEL_NAME

MODELS = {
    DENSE_MODEL_NAME: "1.0.2",
    SPARSE_MODEL_NAME: "1.0.1",
    RERANK_MODEL_NAME: "1.0.2",
}


def set_cluster_settings(client):
    client.transport.perform_request("PUT", "/_cluster/settings", body={
        "persistent": {
            "plugins.ml_commons.only_run_on_ml_node": "false",
            "plugins.ml_commons.model_access_control_enabled": "true",
            "plugins.ml_commons.native_memory_threshold": "99",
        }
    })


def wait_for_task(client, task_id):
    while True:
        task = client.transport.perform_request("GET", f"/_plugins/_ml/tasks/{task_id}")
        if task["state"] in ("COMPLETED", "FAILED"):
            return task
        time.sleep(5)


def deploy_model(client, name, version):
    try:
        model_id = get_model_id(client, name)
        print(f"Already deployed: {name} ({model_id})")
        return
    except ValueError:
        pass

    resp = client.transport.perform_request("POST", "/_plugins/_ml/models/_register?deploy=true", body={
        "name": name,
        "version": version,
        "model_format": "TORCH_SCRIPT",
    })
    task = wait_for_task(client, resp["task_id"])
    print(f"{name}: {task['state']} ({task.get('model_id')})")


def deploy_all_models(client):
    set_cluster_settings(client)
    for name, version in MODELS.items():
        deploy_model(client, name, version)


if __name__ == "__main__":
    deploy_all_models(get_client())
    print("Models ready")