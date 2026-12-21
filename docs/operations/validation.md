# Lab Validation and Testing

## 1. Overview

This document provides the validation procedure for the Kubernetes Observability Lab.

The objective is to verify that:

- All virtual machines are reachable.
- Kubernetes nodes are healthy.
- Kubernetes workloads are running.
- Filebeat collects and forwards container logs.
- Metricbeat collects Kubernetes and infrastructure metrics.
- Elasticsearch stores logs and metrics.
- Logstash receives and processes Beats data.
- Kibana provides access to observability data.
- The deployment availability alert detects the configured failure condition.

Perform these checks after initial installation, configuration changes, or recovery from an outage.

## 2. Lab Architecture Reference

| Virtual machine | Role | Internal IP |
|---|---|---|
| k8s-master | Kubernetes control plane | `192.168.100.10` |
| k8s-worker | Kubernetes worker | `192.168.100.11` |
| elk-server | Elastic Stack | `192.168.100.12` |

The lab uses the `lab-internal` libvirt network for communication between the VMs.

## 3. Virtual Machine Validation

Run on the Fedora host:

```bash
virsh list --all
```

Check the libvirt network:

```bash
virsh net-list --all
```

Verify that the `lab-internal` network is active.

Check connectivity to the three VMs:

```bash
ping -c 4 192.168.100.10
ping -c 4 192.168.100.11
ping -c 4 192.168.100.12
```

A successful ping confirms basic IP reachability, not that every application service is working.

## 4. Kubernetes Validation

Run on k8s-master:

### Check cluster nodes

```bash
kubectl get nodes -o wide
```

Expected result: both `k8s-master` and `k8s-worker` should report `Ready`.

### Check system pods

```bash
kubectl get pods -n kube-system -o wide
```

Check that the required Kubernetes system workloads are running.

### Check all namespaces

```bash
kubectl get pods -A
```

### Check deployments and DaemonSets

```bash
kubectl get deployments -A
kubectl get daemonsets -A
```

### Check cluster information

```bash
kubectl cluster-info
```

### Check API readiness

```bash
kubectl get --raw=/readyz
```

A successful readiness response indicates that the Kubernetes API server is ready.

## 5. Kubernetes Application Validation

The lab includes an NGINX test Deployment with two replicas.

Check its status:

```bash
kubectl get deployment nginx-test
```

Check its pods:

```bash
kubectl get pods -o wide
```

Confirm that the expected replicas are available.

The test workload helps verify that Kubernetes can schedule and maintain application pods.

## 6. Filebeat Validation

Filebeat runs as a systemd service on both Kubernetes nodes.

Run on k8s-master and k8s-worker:

```bash
sudo systemctl status filebeat
```

Check the configuration:

```bash
sudo filebeat test config
```

Expected result:

```text
Config OK
```

Test the Logstash output:

```bash
sudo filebeat test output
```

Check recent logs:

```bash
sudo journalctl -u filebeat -n 100 --no-pager
```

A successful output test confirms connectivity to the configured output. Confirm actual ingestion separately in Elasticsearch.

## 7. Metricbeat Validation

Run on k8s-master.

Check the Metricbeat DaemonSet:

```bash
kubectl get daemonset metricbeat -n kube-system
```

Check the Metricbeat State Deployment:

```bash
kubectl get deployment metricbeat-state -n kube-system
```

Check the related pods:

```bash
kubectl get pods -n kube-system -o wide | grep -E 'metricbeat|kube-state-metrics'
```

Inspect Metricbeat State logs:

```bash
kubectl logs -n kube-system deployment/metricbeat-state --tail=100
```

Inspect the DaemonSet pods individually if needed:

```bash
kubectl get pods -n kube-system --show-labels | grep metricbeat
```

```bash
kubectl logs -n kube-system POD_NAME --tail=100
```

Replace `POD_NAME` with the actual pod name.

## 8. kube-state-metrics Validation

Check the Deployment:

```bash
kubectl get deployment kube-state-metrics -n kube-system
```

Check the Service:

```bash
kubectl get service kube-state-metrics -n kube-system
```

Check its endpoints:

```bash
kubectl get endpoints kube-state-metrics -n kube-system
```

Confirm that the Service has available endpoints and that Metricbeat State can consume the metrics.

## 9. Elastic Stack Validation

Run on elk-server.

### Check services

```bash
sudo systemctl status elasticsearch
sudo systemctl status logstash
sudo systemctl status kibana
```

### Check listening ports

```bash
sudo ss -lntp | grep -E ':9200|:5044|:5601'
```

Expected services:

| Port | Component | Purpose |
|---:|---|---|
| 9200 | Elasticsearch | HTTPS API |
| 5044 | Logstash | Beats input |
| 5601 | Kibana | Web interface |

### Check service logs

```bash
sudo journalctl -u elasticsearch -n 100 --no-pager
sudo journalctl -u logstash -n 100 --no-pager
sudo journalctl -u kibana -n 100 --no-pager
```

### Test Elasticsearch connectivity

```bash
curl -k -I https://192.168.100.12:9200
```

An HTTP authentication response can still indicate that Elasticsearch is reachable. Use authenticated requests to verify access to data.

## 10. Log Ingestion Validation

Filebeat forwards Kubernetes container logs to Logstash.

The configured data flow is:

```text
Kubernetes container logs
          |
          v
       Filebeat
          |
          v
       Logstash
          |
          v
    Elasticsearch
          |
          v
        Kibana
```

Check the Logstash service:

```bash
sudo systemctl status logstash
```

Check its Beats input port:

```bash
sudo ss -lntp | grep ':5044'
```

Use Kibana Discover or an authenticated Elasticsearch request to verify that recent documents are present in:

`k8s-logs-*`

The existence of a listening port does not prove that logs have been indexed successfully.

## 11. Metrics Ingestion Validation

Metricbeat sends metrics directly to Elasticsearch.

The configured index pattern is:

`metricbeat-*`

Use Kibana Dev Tools or an authenticated Elasticsearch request to verify that:

- The Metricbeat index exists.
- Recent documents are present.
- Documents contain expected Kubernetes or infrastructure metrics.
- The selected time range includes the collected data.

## 12. Kibana Validation

Open:

`http://192.168.100.12:5601`

Verify:

- Kibana is accessible.
- The Kubernetes Observability dashboard is available.
- Log data views can retrieve recent events.
- Metric data views can retrieve recent metrics.
- The deployment availability alert is visible.

Check the dashboard's selected time range if recent data is not displayed.

## 13. Alert Validation

The lab contains the alert:

`Kubernetes - Deployment Availability Failure`

The rule uses ES|QL to detect deployments where available replicas are below desired replicas.

Verify:

1. The alert rule exists.
2. The rule evaluation completes successfully.
3. A controlled test condition triggers the alert.
4. The alert returns to a recovered state when the condition clears.

The lab does not currently have an email connector or external notification action configured. Alert visibility in Kibana does not demonstrate external notification delivery.

## 14. Overall Validation Checklist

| Component | Validation | Expected result |
|---|---|---|
| Virtual machines | VM status and connectivity | All VMs running and reachable |
| Kubernetes API | API readiness | Ready |
| Kubernetes nodes | `kubectl get nodes` | Both nodes Ready |
| Kubernetes workloads | Pod status | Required pods Running |
| NGINX test | Deployment replicas | 2 available |
| Filebeat | Service and output test | Active and output reachable |
| Metricbeat | DaemonSet and Deployment | Expected pods available |
| kube-state-metrics | Service and endpoints | Available |
| Elasticsearch | Service and API | Reachable |
| Logstash | Service and port 5044 | Active and reachable |
| Kibana | Web interface | Accessible |
| Log ingestion | `k8s-logs-*` | Recent documents present |
| Metrics ingestion | `metricbeat-*` | Recent documents present |
| Alerting | Controlled test | Alert triggers and recovers |

## 15. Validation Notes

A running service or pod does not automatically prove successful data collection.

Validate each stage independently:

- Service status confirms that a process is running.
- Network checks confirm basic connectivity.
- Output tests confirm that a configured destination can be reached.
- Elasticsearch index checks confirm that data is being stored.
- Kibana checks confirm that the stored data can be explored.

Record failures and corrective actions in the troubleshooting documentation.
