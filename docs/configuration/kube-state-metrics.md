# kube-state-metrics Configuration

## 1. Overview

kube-state-metrics is a Kubernetes monitoring component that exposes metrics about the state of Kubernetes objects.

In this lab, it provides cluster resource information to the `metricbeat-state` Deployment.

It complements the main Metricbeat DaemonSet:

- **Metricbeat DaemonSet:** Collects node-level and Kubernetes metrics.
- **kube-state-metrics:** Exposes Kubernetes object-state metrics.
- **Metricbeat State:** Collects those metrics and sends them to Elasticsearch.

## 2. Architecture and Data Flow

The monitoring flow is:

1. Kubernetes maintains the state of cluster resources.
2. kube-state-metrics reads Kubernetes API objects.
3. kube-state-metrics exposes metrics through its Kubernetes Service.
4. `metricbeat-state` reads the metrics endpoint.
5. Metricbeat sends the collected data directly to Elasticsearch over HTTPS.
6. Kibana can use the indexed metrics for visualization.

### Service endpoint

| Property | Value |
|---|---|
| Namespace | `kube-system` |
| Service | `kube-state-metrics` |
| DNS name | `kube-state-metrics.kube-system.svc` |
| Port | `8080` |
| Metricbeat consumer | `metricbeat-state` |

The configured Metricbeat endpoint is:

`kube-state-metrics.kube-system.svc:8080`

## 3. Kubernetes Resources

The kube-state-metrics deployment is maintained on k8s-master in:

`~/k8s-observability/kube-state-metrics/`

The audited manifest files are:

| Manifest | Purpose |
|---|---|
| `cluster-role.yaml` | Cluster-level permissions |
| `service-account.yaml` | Kubernetes ServiceAccount |
| `cluster-role-binding.yaml` | Connects the ServiceAccount to its RBAC permissions |
| `deployment.yaml` | Runs kube-state-metrics |
| `service.yaml` | Exposes the metrics endpoint |
| `metricbeat-state.yaml` | Deploys the Metricbeat State collector |

## 4. RBAC

kube-state-metrics requires permission to read Kubernetes resources through the Kubernetes API.

The lab uses Kubernetes RBAC resources:

- ClusterRole
- ServiceAccount
- ClusterRoleBinding

These resources provide the identity and permissions required by the workload.

Inspect the deployed RBAC resources rather than assuming their exact rules:

```bash
kubectl get serviceaccount -n kube-system
kubectl get clusterrole
kubectl get clusterrolebinding
```

To inspect the relevant resource definitions:

```bash
kubectl describe deployment kube-state-metrics -n kube-system
```

## 5. Verify the Deployment

Run the following commands on k8s-master.

Check the Deployment:

```bash
kubectl get deployment kube-state-metrics -n kube-system
```

Check its pods:

```bash
kubectl get pods -n kube-system | grep kube-state-metrics
```

Inspect the Deployment:

```bash
kubectl describe deployment kube-state-metrics -n kube-system
```

Check the Service:

```bash
kubectl get service kube-state-metrics -n kube-system
```

Inspect the Service configuration:

```bash
kubectl describe service kube-state-metrics -n kube-system
```

## 6. Verify the Metrics Endpoint

First, confirm that the Service exists:

```bash
kubectl get svc kube-state-metrics -n kube-system
```

Check its endpoints:

```bash
kubectl get endpoints kube-state-metrics -n kube-system
```

If the endpoint is available, test it from inside the cluster using an existing diagnostic pod or an approved temporary diagnostic container.

The expected service address is:

`kube-state-metrics.kube-system.svc:8080`

The metrics endpoint should expose Prometheus-format text metrics.

## 7. Verify Metricbeat Integration

The `metricbeat-state` Deployment consumes the kube-state-metrics endpoint.

Check both workloads:

```bash
kubectl get deployment kube-state-metrics metricbeat-state -n kube-system
```

Check their pods:

```bash
kubectl get pods -n kube-system -o wide | grep -E 'kube-state-metrics|metricbeat-state'
```

Inspect Metricbeat State logs:

```bash
kubectl logs -n kube-system deployment/metricbeat-state --tail=100
```

Look for connection errors, authentication errors, or metric collection errors.

A running Deployment does not by itself confirm that metrics are reaching Elasticsearch. Verify the Elasticsearch index and recent documents as well.

## 8. Troubleshooting

### Pod is not running

```bash
kubectl get pods -n kube-system
kubectl describe pod POD_NAME -n kube-system
```

Replace `POD_NAME` with the actual pod name.

### Service has no endpoints

```bash
kubectl get svc kube-state-metrics -n kube-system
kubectl get endpoints kube-state-metrics -n kube-system
kubectl get pods -n kube-system -o wide | grep kube-state-metrics
```

Check the Deployment and Service configuration for selector and readiness issues.

### Metricbeat State cannot connect

```bash
kubectl logs -n kube-system deployment/metricbeat-state --tail=100
kubectl describe deployment metricbeat-state -n kube-system
```

Confirm that the configured endpoint is:

`kube-state-metrics.kube-system.svc:8080`

### RBAC errors

Inspect the relevant ServiceAccount, ClusterRole and ClusterRoleBinding:

```bash
kubectl get serviceaccount -n kube-system
kubectl get clusterrole
kubectl get clusterrolebinding
```

Review the workload's logs for Kubernetes API permission errors.

## 9. Security Considerations

- Grant only the Kubernetes API permissions required by the component.
- Avoid unnecessary cluster-wide permissions.
- Review ServiceAccount and RBAC bindings periodically.
- Do not expose the metrics endpoint outside the cluster unless required.
- Do not commit credentials or other sensitive configuration to Git.
