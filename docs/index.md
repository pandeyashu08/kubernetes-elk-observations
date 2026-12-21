# Kubernetes Observability Lab

A self-hosted Kubernetes observability environment built with
Kubernetes, kubeadm, containerd and the Elastic Stack.

Monitor Kubernetes infrastructure, collect container logs, analyse
metrics and detect deployment availability failures through Kibana.

[Explore Architecture](architecture/overview.md)
[Getting Started](installation/virtual-machines.md)

---

![Conceptual isometric illustration of the Kubernetes Observability Lab](assets/images/hero-architecture.png)

*Conceptual illustration: simplified, not to scale.*

## Observability in Action

The following screenshots are from the running Kibana environment, showing collected Kubernetes log data and the observability dashboard.

### Cluster Dashboard

![Kibana Kubernetes observability dashboard overview](assets/images/kibana-dashboard-overview.webp)

*Cluster observability dashboard with the logging pipeline, telemetry sources and data views.*

### Log Analytics

![Kibana log analytics panels](assets/images/kibana-dashboard-logs.webp)

*Log event volume over time, distribution by Kubernetes node and namespace, and workload log analysis.*

For dashboard configuration and implementation details, see the
[Kibana Dashboard Guide](configuration/kibana-dashboard.md).

---

## Project at a Glance

| Component | Implementation |
|---|---|
| Host | Fedora Linux |
| Virtualization | KVM / libvirt |
| Guest OS | AlmaLinux 10.3 |
| Kubernetes | v1.37.4 |
| Container Runtime | containerd 2.4.3 |
| Networking | Flannel |
| Logging | Filebeat + Logstash |
| Metrics | Metricbeat |
| Storage and Search | Elasticsearch 9.6.0 |
| Visualization | Kibana 9.6.0 |

## Infrastructure Overview

The lab uses three virtual machines connected through a libvirt
internal network.

| Node | Address | Responsibility |
|---|---|---|
| k8s-master | 192.168.100.10 | Kubernetes control plane |
| k8s-worker | 192.168.100.11 | Kubernetes workloads |
| elk-server | 192.168.100.12 | Elastic Stack |

Network: `192.168.100.0/24`

Gateway: `192.168.100.1`

## Observability Architecture

### Logging

Container logs are collected from Kubernetes nodes using Filebeat.

```mermaid
flowchart TD
    A["Kubernetes Container Logs"] --> B["Filebeat (systemd service on each node)"]
    B --> C["Logstash"]
    C --> D["Elasticsearch"]
    D --> E["Kibana"]
```

### Metrics

```mermaid
flowchart TD
    A["Kubernetes Nodes and Workloads"] --> B["Metricbeat DaemonSet"]
    B --> C["Elasticsearch"]
    C --> D["Kibana"]

    E["Kubernetes API"] --> F["kube-state-metrics"]
    F --> G["Metricbeat State Collector"]
    G --> C
```
