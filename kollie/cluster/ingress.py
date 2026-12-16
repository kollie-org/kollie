import os

from kubernetes import client

from kollie.exceptions import KollieConfigError

DEFAULT_INGRESS_LABEL_SELECTOR = (
    "tails-environment={env_name},tails-app-name={app_name}"
)


def get_ingress(env_name: str, app_name: str) -> client.V1Ingress | None:
    """Find the first Ingress matching the configured label selector.

    KOLLIE_INGRESS_LABEL_SELECTOR is a Kubernetes label selector template.
    Kollie replaces {env_name} and {app_name} with the environment and app names.
    """
    template = (
        os.getenv("KOLLIE_INGRESS_LABEL_SELECTOR") or DEFAULT_INGRESS_LABEL_SELECTOR
    )
    try:
        label_selector = template.format(env_name=env_name, app_name=app_name)
    except (IndexError, KeyError, ValueError) as error:
        raise KollieConfigError(
            message=(
                f"Invalid KOLLIE_INGRESS_LABEL_SELECTOR {template!r}: "
                "only {env_name} and {app_name} placeholders are supported"
            )
        ) from error

    api = client.NetworkingV1Api()
    ingresses = api.list_ingress_for_all_namespaces(label_selector=label_selector)
    if ingresses.items:
        return ingresses.items[0]
    return None
