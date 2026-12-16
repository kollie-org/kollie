import pytest

from kollie.cluster.ingress import get_ingress
from kollie.exceptions import KollieConfigError


@pytest.mark.parametrize(
    ("template", "expected_selector"),
    [
        (None, "tails-environment=test-env,tails-app-name=test-app"),
        ("", "tails-environment=test-env,tails-app-name=test-app"),
        (
            "tails-app-environment={env_name},tails-app-name={app_name}",
            "tails-app-environment=test-env,tails-app-name=test-app",
        ),
        (
            "app.kubernetes.io/instance={app_name}",
            "app.kubernetes.io/instance=test-app",
        ),
        (
            "env={env_name},app={app_name},tier=web",
            "env=test-env,app=test-app,tier=web",
        ),
    ],
)
def test_get_ingress_uses_configured_label_selector(
    mocker, monkeypatch, template, expected_selector
):
    if template is None:
        monkeypatch.delenv("KOLLIE_INGRESS_LABEL_SELECTOR", raising=False)
    else:
        monkeypatch.setenv("KOLLIE_INGRESS_LABEL_SELECTOR", template)

    mock_api = mocker.patch("kubernetes.client.NetworkingV1Api", autospec=True)
    list_ingresses = mock_api.return_value.list_ingress_for_all_namespaces
    ingress = mocker.sentinel.ingress
    list_ingresses.return_value.items = [ingress]

    assert get_ingress("test-env", "test-app") is ingress
    list_ingresses.assert_called_once_with(label_selector=expected_selector)


@pytest.mark.parametrize(
    "template",
    ["env={environment}", "env={}", "env={env_name"],
)
def test_get_ingress_rejects_invalid_label_selector(mocker, monkeypatch, template):
    monkeypatch.setenv("KOLLIE_INGRESS_LABEL_SELECTOR", template)
    mock_api = mocker.patch("kubernetes.client.NetworkingV1Api", autospec=True)

    with pytest.raises(KollieConfigError, match="KOLLIE_INGRESS_LABEL_SELECTOR"):
        get_ingress("test-env", "test-app")

    mock_api.return_value.list_ingress_for_all_namespaces.assert_not_called()
