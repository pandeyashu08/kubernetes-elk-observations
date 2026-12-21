# Kibana Dashboard Configuration

## 1. Overview

Kibana provides the visualization and monitoring interface for the Elastic Stack.

In this Kubernetes Observability Lab, Kibana is used to explore collected logs and metrics, monitor Kubernetes resources, and view alert results.

### Dashboard information

| Property | Value |
|---|---|
| Application | Kibana |
| Server | elk-server |
| Version | 9.6.0 |
| URL | `http://192.168.100.12:5601` |
| Dashboard | Kubernetes Observability \| Modern Dashboard |

## 2. Access Kibana

Open the following address from a machine that can reach the lab's internal network:

`http://192.168.100.12:5601`

Confirm that the Kibana service is running on elk-server:

```bash
sudo systemctl status kibana
```

Check whether port 5601 is listening:

```bash
sudo ss -lntp | grep ':5601'
```

Check the service logs:

```bash
sudo journalctl -u kibana -n 100 --no-pager
```

## 3. Observability Data Sources

The lab collects two main categories of observability data.

| Data source | Collection component | Elasticsearch destination |
|---|---|---|
| Kubernetes container logs | Filebeat | `k8s-logs-*` |
| Kubernetes and node metrics | Metricbeat | `metricbeat-*` |

Filebeat sends logs to Logstash, which forwards them to Elasticsearch.

Metricbeat sends metrics directly to Elasticsearch over HTTPS.

### Data flow

**Logs:**

Kubernetes containers → Filebeat → Logstash → Elasticsearch → Kibana

**Metrics:**

Kubernetes nodes and cluster resources → Metricbeat → Elasticsearch → Kibana

## 4. Elasticsearch Index Patterns

The lab uses the following index patterns:

| Index pattern | Purpose |
|---|---|
| `k8s-logs-*` | Kubernetes container logs |
| `metricbeat-*` | Kubernetes and infrastructure metrics |

These patterns can be used when creating Kibana data views.

A data view allows Kibana to search and visualize documents stored in matching Elasticsearch indices.

### Verify indices

Use Kibana Dev Tools or an authenticated Elasticsearch request to inspect the indices.

Example API request:

```http
GET _cat/indices/k8s-logs-*,metricbeat-*?v
```

The request requires appropriate Elasticsearch authentication.

## 5. Kubernetes Observability Dashboard

The lab dashboard is named:

`Kubernetes Observability | Modern Dashboard`

It provides a central view of Kubernetes observability information.

Useful monitoring areas include:

- Kubernetes node health
- Pod status and resource information
- Deployment availability
- Container and infrastructure metrics
- Kubernetes application logs
- Cluster resource state

The exact visualization names, panel configurations and saved-object identifiers should be documented from the actual Kibana dashboard export rather than assumed.

## 6. Exploring Kubernetes Logs

Use the Kibana Discover application to search the `k8s-logs-*` data view.

Useful investigation dimensions include:

- Kubernetes node
- Container name
- Namespace
- Pod name
- Log message
- Event timestamp

Example investigation workflow:

1. Open Discover.
2. Select the Kubernetes logs data view.
3. Set an appropriate time range.
4. Search for a pod or container.
5. Inspect matching log events.
6. Compare events across nodes and namespaces.

## 7. Exploring Metrics

Use the `metricbeat-*` data view to explore collected metrics.

Possible investigation areas include:

- Node-level resource usage
- Pod and container metrics
- Deployment state
- Kubernetes resource availability
- Cluster-level object metrics

Use an appropriate time range when comparing metrics.

Metric availability depends on the Metricbeat modules and metricsets configured in the cluster.

## 8. Alerting Integration

The lab includes an Elasticsearch alert named:

`Kubernetes - Deployment Availability Failure`

The alert uses ES|QL to detect deployments where available replicas are below desired replicas.

The alert was tested and successfully triggered.

This confirms that the alert condition can detect the configured deployment availability failure scenario.

The lab does not currently have an email connector or email alert action configured.

For operational use, configure an appropriate notification connector and test its delivery separately.

## 9. Troubleshooting

### Kibana is unavailable

On elk-server:

```bash
sudo systemctl status kibana
sudo journalctl -u kibana -n 100 --no-pager
sudo ss -lntp | grep ':5601'
```

### No Kubernetes logs appear

Check Filebeat on the Kubernetes nodes:

```bash
sudo systemctl status filebeat
sudo journalctl -u filebeat -n 100 --no-pager
```

Check Logstash:

```bash
sudo systemctl status logstash
sudo journalctl -u logstash -n 100 --no-pager
```

Check Elasticsearch:

```bash
sudo systemctl status elasticsearch
```

### No metrics appear

On k8s-master:

```bash
kubectl get pods -n kube-system | grep metricbeat
```

Inspect Metricbeat logs:

```bash
kubectl logs -n kube-system deployment/metricbeat-state --tail=100
```

Also check the Metricbeat DaemonSet pods and Elasticsearch index availability.

### Dashboard has no recent data

Check the selected time range first.

Then verify:

1. The relevant Elasticsearch index exists.
2. Recent documents are being indexed.
3. The data view matches the index name.
4. The dashboard uses the correct data view.
5. The time field is configured correctly.

## 10. Security Considerations

- Restrict access to Kibana and Elasticsearch.
- Use authenticated access with appropriate roles.
- Avoid exposing Elasticsearch or Kibana directly to untrusted networks.
- Use HTTPS and trusted certificates for production deployments.
- Do not include credentials, tokens or sensitive exports in the Git repository.
