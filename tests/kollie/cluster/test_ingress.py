import pytest

from kollie.cluster.ingress import get_ingress


@pytest.mark.parametrize(
    ("overrides", "expected_selector"),
    [
        ({}, "tails-environment=test-env,tails-app-name=test-app"),
        (
            {"KOLLIE_INGRESS_ENVIRONMENT_LABEL_KEY": "preview.example.com/environment"},
            "preview.example.com/environment=test-env,tails-app-name=test-app",
        ),
        (
            {"KOLLIE_INGRESS_APP_LABEL_KEY": "app.kubernetes.io/name"},
            "tails-environment=test-env,app.kubernetes.io/name=test-app",
        ),
        (
            {
                "KOLLIE_INGRESS_ENVIRONMENT_LABEL_KEY": "preview.example.com/environment",
                "KOLLIE_INGRESS_APP_LABEL_KEY": "app.kubernetes.io/name",
            },
            "preview.example.com/environment=test-env,app.kubernetes.io/name=test-app",
        ),
        (
            {
                "KOLLIE_INGRESS_ENVIRONMENT_LABEL_KEY": "",
                "KOLLIE_INGRESS_APP_LABEL_KEY": "",
            },
            "tails-environment=test-env,tails-app-name=test-app",
        ),
    ],
)
def test_get_ingress_uses_configured_label_keys(
    mocker, monkeypatch, overrides, expected_selector
):
    monkeypatch.delenv("KOLLIE_INGRESS_ENVIRONMENT_LABEL_KEY", raising=False)
    monkeypatch.delenv("KOLLIE_INGRESS_APP_LABEL_KEY", raising=False)
    for key, value in overrides.items():
        monkeypatch.setenv(key, value)

    mock_api = mocker.patch("kubernetes.client.NetworkingV1Api", autospec=True)
    list_ingresses = mock_api.return_value.list_ingress_for_all_namespaces
    ingress = mocker.sentinel.ingress
    list_ingresses.return_value.items = [ingress]

    assert get_ingress("test-env", "test-app") is ingress
    list_ingresses.assert_called_once_with(label_selector=expected_selector)
