# Metricbeat Configuration

Metricbeat collects system-level and Kubernetes metrics and sends them directly to Elasticsearch.

The lab uses two Metricbeat workloads to monitor Kubernetes nodes and cluster resources.

## 1. Architecture

| Component | Deployment | Purpose |
|---|---|---|
| Metricbeat | DaemonSet | Node-level and Kubernetes metrics |
| Metricbeat State | Deployment | Cluster-level resource state metrics |
| Elasticsearch | elk-server | Metrics storage and indexing |

Both workloads run in the `kube-system` namespace.

### Data flow

1. Metricbeat runs on each Kubernetes node.
2. It collects system and Kubernetes metrics.
3. The Metricbeat State deployment collects cluster resource information through kube-state-metrics.
4. Both workloads send metrics directly to Elasticsearch over HTTPS.
5. Kibana uses the indexed metrics for dashboards and monitoring.

Metricbeat does not send its metrics through Logstash.

## 2. Metricbeat DaemonSet

The main Metricbeat workload is deployed as a Kubernetes DaemonSet.

| Property | Value |
|---|---|
| Workload | `metricbeat` |
| Type | DaemonSet |
| Namespace | kube-system |
| Image | `docker.elastic.co/beats/metricbeat-wolfi:9.6.0` |
| Expected pods | 2 |
| Deployment scope | One pod per Kubernetes node |

The DaemonSet uses host networking and mounts host filesystem paths required for collecting node metrics.

Important mounted paths include:

- `/proc`
- `/sys/fs/cgroup`
- `/var/lib/metricbeat-data`

The workload also uses a Kubernetes ServiceAccount and token for Kubernetes API access.

### Verify the DaemonSet

Run on k8s-master:

```bash
kubectl get daemonset metricbeat -n kube-system
```

Check its pods:

```bash
kubectl get pods -n kube-system -o wide | grep metricbeat
```

Check the DaemonSet details:

```bash
kubectl describe daemonset metricbeat -n kube-system
```

## 3. Metricbeat State Deployment

The second workload is a Deployment named `metricbeat-state`.

| Property | Value |
|---|---|
| Workload | `metricbeat-state` |
| Type | Deployment |
| Namespace | kube-system |
| Expected replicas | 1 |
| Metrics source | kube-state-metrics |
| Metrics endpoint | `kube-state-metrics.kube-system.svc:8080` |

This workload collects cluster-level resource state information.

The configured metricsets include:

- Nodes
- Pods
- Containers
- Deployments
- DaemonSets
- ReplicaSets
- StatefulSets
- Jobs
- CronJobs
- Services
- Persistent volumes
- Persistent volume claims
- Resource quotas
- Storage classes

### Verify the Deployment

```bash
kubectl get deployment metricbeat-state -n kube-system
```

Check its pods:

```bash
kubectl get pods -n kube-system -o wide | grep metricbeat-state
```

Inspect its configuration:

```bash
kubectl describe deployment metricbeat-state -n kube-system
```

## 4. Elasticsearch Output

Both Metricbeat workloads send metrics directly to Elasticsearch.

| Setting | Value |
|---|---|
| Elasticsearch address | `https://192.168.100.12:9200` |
| Protocol | HTTPS |
| Index pattern | `metricbeat-YYYY.MM.dd` |
| Credentials | Kubernetes Secret |
| Secret name | `metricbeat-es-credentials` |

The Elasticsearch credentials are stored in a Kubernetes Secret rather than embedded directly in the documentation.

Do not print or commit the Secret values.

## 5. Kubernetes Manifests

The original manifests are maintained on k8s-master in:

`~/k8s-observability/metricbeat/`

The files include:

| File | Purpose |
|---|---|
| `metricbeat-rbac.yaml` | ServiceAccount and RBAC permissions |
| `metricbeat-config.yaml` | Metricbeat configuration |
| `metricbeat-daemonset.yaml` | DaemonSet deployment |
| `fix-metricbeat-kubernetes.sh` | Metricbeat module configuration correction |

### Inspect the manifests

Run on k8s-master:

```bash
cd ~/k8s-observability
find metricbeat -maxdepth 2 -type f -print
```

Inspect the DaemonSet:

```bash
kubectl get daemonset metricbeat -n kube-system -o yaml
```

Inspect the configuration:

```bash
kubectl get configmap -n kube-system | grep metricbeat
```

Do not expose Secret values when sharing manifest output.

## 6. Metricbeat Module Configuration

The lab uses Kubernetes modules to collect metrics from Kubernetes components.

The main DaemonSet communicates with the kubelet through port `10250`.

The Metricbeat State workload obtains cluster resource metrics from kube-state-metrics through its Kubernetes service.

The `fix-metricbeat-kubernetes.sh` script is part of the lab's configuration workflow. It corrects the Metricbeat module configuration path and performs a DaemonSet rollout.

Before running it, inspect the script:

```bash
sed -n '1,240p' ~/k8s-observability/metricbeat/fix-metricbeat-kubernetes.sh
```

Do not rerun configuration-changing scripts blindly on a working cluster.

## 7. Verify Metricbeat Workloads

Run these commands on k8s-master.

Check both workloads:

```bash
kubectl get daemonset metricbeat -n kube-system
kubectl get deployment metricbeat-state -n kube-system
```

Check pod status:

```bash
kubectl get pods -n kube-system -o wide | grep -E 'metricbeat|kube-state-metrics'
```

Check logs for the DaemonSet pods:

```bash
kubectl logs -n kube-system -l app=metricbeat --tail=100
```

If the label selector does not match, identify the actual pod names first:

```bash
kubectl get pods -n kube-system --show-labels | grep metricbeat
```

Then inspect an individual pod:

```bash
kubectl logs -n kube-system POD_NAME --tail=100
```

Replace `POD_NAME` with the actual pod name.

## 8. Verify Elasticsearch Indices

Metricbeat data is stored in Elasticsearch.

From a machine with access to the authenticated Elasticsearch API, inspect the indices using the configured credentials.

Expected index pattern:

`metricbeat-*`

Use Kibana's Dev Tools or an authenticated Elasticsearch request to check whether recent documents are being indexed.

The presence of a running Metricbeat pod alone does not prove successful ingestion.

## 9. Troubleshooting

### Metricbeat pods are not running

```bash
kubectl get pods -n kube-system -o wide
kubectl describe pods -n kube-system
```

Check recent events:

```bash
kubectl get events -n kube-system --sort-by=.lastTimestamp
```

### Metricbeat cannot access the kubelet

Check the node and kubelet:

```bash
kubectl get nodes -o wide
```

Inspect Metricbeat logs:

```bash
kubectl logs -n kube-system POD_NAME --tail=100
```

### Metricbeat cannot reach Elasticsearch

Check the ELK server:

```bash
sudo ss -lntp | grep ':9200'
```

From a Kubernetes node, test the endpoint:

```bash
curl -k -I https://192.168.100.12:9200
```

An authentication response still indicates that the endpoint is reachable.

### Metricbeat State cannot collect cluster metrics

Check kube-state-metrics:

```bash
kubectl get deployment kube-state-metrics -n kube-system
kubectl get service kube-state-metrics -n kube-system
kubectl get pods -n kube-system | grep kube-state-metrics
```

Check the Metricbeat State pod logs:

```bash
kubectl logs -n kube-system POD_NAME --tail=100
```

## 10. Security Considerations

- Keep Elasticsearch credentials inside Kubernetes Secrets.
- Restrict access to Metricbeat ServiceAccounts and RBAC permissions.
- Review TLS verification settings before production use.
- The audited lab configuration uses disabled TLS verification for Metricbeat Elasticsearch connections. This is not recommended for production.
- Do not commit Secret manifests containing actual credentials.
- Review host filesystem mounts and Kubernetes API permissions before adapting the deployment for production.
