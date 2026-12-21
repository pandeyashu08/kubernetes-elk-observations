# Kubernetes Observability Lab

A self-hosted Kubernetes observability environment built using
**Kubernetes, kubeadm, containerd and the Elastic Stack**.

This project demonstrates how to collect, process, monitor and visualize
Kubernetes logs, infrastructure metrics and workload availability in a
virtualized Linux environment.

> A hands-on learning and experimentation lab focused on Kubernetes
> administration, Linux infrastructure and observability.
> It is **not** a production-grade deployment.

---

![Conceptual isometric illustration of the Kubernetes Observability Lab](docs/assets/images/hero-architecture.png)

*Conceptual illustration: simplified, not to scale.*


## Project Overview

The environment consists of three AlmaLinux 10.3 virtual machines running
on a Fedora host using KVM/libvirt.

| Virtual Machine | Role | IP Address | RAM | vCPU |
|---|---|---|---:|---:|
| k8s-master | Kubernetes control plane | 192.168.100.10 | 2 GB | 2 |
| k8s-worker | Kubernetes worker | 192.168.100.11 | 2 GB | 2 |
| elk-server | Elastic Stack | 192.168.100.12 | 6 GB | 2 |

The ELK server reports approximately 5.5 GiB usable memory.

**Networking:** libvirt NAT network plus an internal bridge (`virbr1`) on
`192.168.100.0/24`, with gateway `192.168.100.1`.

## Architecture

The project has two independent observability pipelines.

### Logging Pipeline

Container logs (`/var/log/containers/*.log`) are collected on every node by
Filebeat, enriched with Kubernetes metadata and sent to Logstash
(Beats input `192.168.100.12:5044`).

```mermaid
flowchart LR
    A["Container logs"] --> B["Filebeat (systemd service on each node)"]
    B --> C["Logstash"]
    C --> D["Elasticsearch"]
    D --> E["Kibana"]
```

### Metrics Pipeline

The Metricbeat DaemonSet runs on both Kubernetes nodes and collects
node, system, pod, container and volume metrics.

Kubernetes object-state metrics follow a separate collection path:
kube-state-metrics exposes Kubernetes object information, and a dedicated
Metricbeat state-collector Deployment collects those metrics.

Metricbeat sends metrics **directly to Elasticsearch over HTTPS**.
Metrics do **not** pass through Logstash.

```mermaid
flowchart LR
    A["Nodes and workloads"] --> B["Metricbeat DaemonSet"]
    B --> C["Elasticsearch"]
    C --> D["Kibana"]

    E["Kubernetes API"] --> F["kube-state-metrics"]
    F --> G["Metricbeat state collector"]
    G --> C
```

## Technology Stack

| Layer | Technology |
|---|---|
| Host | Fedora Linux, KVM/libvirt |
| Guest OS | AlmaLinux 10.3 |
| Kubernetes | v1.37.4, kubeadm, containerd 2.4.3, Flannel CNI |
| Search and storage | Elasticsearch 9.6.0 |
| Log processing | Logstash 9.6.0 |
| Visualization | Kibana 9.6.0 |
| Log shipper | Filebeat 9.6.0 (systemd service on each node) |
| Metrics shipper | Metricbeat 9.6.0 (DaemonSet and state-collector Deployment) |
| Object-state metrics source | kube-state-metrics v2.21.0 |
| Documentation | Markdown, Zensical, GitHub Pages, GitHub Actions |

There is no Prometheus server and no Grafana in this project.
kube-state-metrics is used only as a metrics source for Metricbeat.

## Kubernetes Environment

- One control-plane node and one worker node
- Pod CIDR `10.244.0.0/16` (Flannel)
- Control-plane components run as static Pods managed by kubelet
- Flannel, Metricbeat and kube-state-metrics run as Kubernetes workloads,
  not as independent systemd services

## Kibana

| Item | Value |
|---|---|
| Kibana | `http://192.168.100.12:5601` |
| Elasticsearch | `https://192.168.100.12:9200` |
| Data view | Kubernetes Logs |
| Dashboard | Kubernetes Observability \| Modern Dashboard |

## Alerting

Rule: **Kubernetes - Deployment Availability Failure**

An Elasticsearch query rule using ES|QL that checks whether the available
replicas of a Deployment are below the desired replicas. The rule was tested
and produced an active alert.

No alert connector is configured, so **no email or other notifications are
sent**. The alert is visible inside Kibana only.

## Startup and Recovery

Four helper scripts are used on the lab VMs for recovery and verification after a reboot:

| Script | Runs on |
|---|---|
| `elk-stack-startup.sh` | elk-server |
| `k8s-master-startup.sh` | k8s-master |
| `k8s-worker-startup.sh` | k8s-worker |
| `observability-health-check.sh` | k8s-master |

Services enabled in systemd start automatically after a reboot.

These scripts provide additional recovery and verification steps; they are not required for normal systemd startup. The operational script files are maintained on their respective lab VMs and are not included in this repository.

## Security Notes

- No passwords, tokens, private keys or `admin.conf` are published here.
  Sensitive values in documentation use placeholders.
- Some lab Metricbeat configurations disable TLS certificate verification.
  This is acceptable only in an isolated lab and is **not recommended for
  production**.
- This repository describes a learning and experimentation environment.

## Documentation

Full guides (installation, configuration, operations, troubleshooting) are
in the [`docs/`](docs/) folder and are built into a website with Zensical:
<https://pandeyashu08.github.io/kubernetes-elk-observations/>
(live once GitHub Pages deployment is complete).
