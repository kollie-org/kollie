import os

from kubernetes import client


def get_ingress(env_name: str, app_name: str) -> client.V1Ingress | None:
    """Find the first Ingress matching the environment and app labels."""
    environment_label_key = (
        os.getenv("KOLLIE_INGRESS_ENVIRONMENT_LABEL_KEY") or "tails-environment"
    )
    app_label_key = os.getenv("KOLLIE_INGRESS_APP_LABEL_KEY") or "tails-app-name"
    label_selector = f"{environment_label_key}={env_name},{app_label_key}={app_name}"

    api = client.NetworkingV1Api()
    ingresses = api.list_ingress_for_all_namespaces(label_selector=label_selector)

    if ingresses.items:
        return ingresses.items[0]

    return None
