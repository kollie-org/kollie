# Kollie Helm Chart

This chart is pushed to GHCR as an OCI artifact. You can use in Flux like this:

```
apiVersion: source.toolkit.fluxcd.io/v1
kind: OCIRepository
metadata:
  name: kollie
  namespace: kollie
spec:
  interval: 12h
  layerSelector:
    mediaType: "application/vnd.cncf.helm.chart.content.v1.tar+gzip"
    operation: copy
  url: oci://ghcr.io/kollie-org/charts/kollie
  ref:
    tag: "0.3.0"
```

An example Helm Release of Kollie might look something like this:

```
apiVersion: helm.toolkit.fluxcd.io/v2
kind: HelmRelease
metadata:
  name: kollie
  namespace: kollie
spec:
  chartRef:
    kind: OCIRepository
    name: kollie
  interval: 1h
  values:
    replicaCount: 2
    ingress:
      className: ingress-nginx-internal
      enabled: true
      hosts:
        - host: kollie.mydomain.com
          paths:
            - path: /
              pathType: Prefix
      tls:
        - hosts:
            - kollie.mydomain.com
      annotations:
        # nginx.ingress.kubernetes.io/configuration-snippet: |
        #   proxy_set_header x-auth-request-email "placeholder@mydomain.com";
        #   proxy_set_header x-auth-request-user "Placeholder User";
        nginx.ingress.kubernetes.io/auth-signin: "https://auth.mydomain.com/oauth2/start?rd=https%3A%2F%2F$host$request_uri"
        nginx.ingress.kubernetes.io/auth-url: "http://oauth2-proxy.auth.svc.cluster.local/oauth2/auth"
        nginx.ingress.kubernetes.io/auth-response-headers: "X-Auth-Request-User, X-Auth-Request-Email"
    resources:
      requests:
        cpu: 5m
        memory: 105Mi
      limits:
        memory: 300Mi
    daemon:
      resources:
        requests:
          cpu: 5m
          memory: 128Mi
        limits:
          memory: 384Mi
```

Please see [values.yaml](./values.yaml) for more details on how to configure Kollie. Watch this space for an example repository with a complete example.

## Ingress lookup

Kollie finds an app's Ingress with the label selector `tails-environment={env_name},tails-app-name={app_name}`. Set `config.ingressLabelSelector` if your Ingresses use different labels:

```yaml
config:
  ingressLabelSelector: "preview.example.com/environment={env_name},app.kubernetes.io/name={app_name}"
```

The value is a Kubernetes label selector template. Kollie replaces `{env_name}` and `{app_name}` with the environment and app names, so the selector can use any number of labels. An omitted or empty value uses the default. Outside Helm, set `KOLLIE_INGRESS_LABEL_SELECTOR` on the web process.
