# Kubernetes Observability Lab

A self-hosted Kubernetes observability environment built with **Kubernetes, kubeadm, containerd and the Elastic Stack**.

This project brings together centralized logging, infrastructure metrics, Kubernetes workload visibility and alerting in a virtualized Linux environment.

< p ></p>

## Dashboard Preview

![Kubernetes Observability Dashboard](docs/assets/images/kibana-dashboard-overview.webp)

*Cluster overview — Kibana dashboard running on the lab environment.*

![Kubernetes Log Analytics](docs/assets/images/kibana-dashboard-logs.webp)

*Log analytics — event volume, activity over time and node-level log distribution.*

## Architecture

![Observability Data Flow](docs/assets/images/observability-data-flow.svg)

### Logging pipeline

`Kubernetes → Filebeat → Logstash → Elasticsearch → Kibana`

### Metrics pipeline

`Metricbeat → Elasticsearch → Kibana`

Kubernetes object-state metrics are collected through **kube-state-metrics** and a dedicated Metricbeat state collector.

## What This Lab Demonstrates

- Kubernetes cluster deployment using kubeadm, containerd and Flannel.
- Centralized Kubernetes log collection using Filebeat and Logstash.
- Infrastructure and Kubernetes metrics collection using Metricbeat.
- Kubernetes workload-state monitoring through kube-state-metrics.
- Kibana dashboards for log and metrics exploration.
- An ES|QL-based alert for Deployment replica availability.

## Infrastructure

| Component | Implementation |
|---|---|
| Host | Fedora Linux |
| Virtualization | KVM / libvirt |
| Guest OS | AlmaLinux 10.3 |
| Kubernetes | v1.37.4 |
| Container runtime | containerd 2.4.3 |
| Networking | Flannel |
| Elastic Stack | 9.6.0 |
| Metrics source | kube-state-metrics v2.21.0 |

The lab runs across three virtual machines: one Kubernetes control-plane node, one worker node and one Elastic Stack server.

## Documentation

The detailed documentation covers architecture, installation, configuration, operations, validation and troubleshooting.

**[Open the Project Documentation](https://pandeyashu08.github.io/kubernetes-elk-observations/)**

Useful guides:

- [Architecture Overview](docs/architecture/overview.md)
- [Virtual Machine Setup](docs/installation/virtual-machines.md)
- [Kubernetes Installation](docs/installation/kubernetes.md)
- [Elastic Stack Installation](docs/installation/elk-stack.md)
- [Kibana Dashboard](docs/configuration/kibana-dashboard.md)
- [Validation](docs/operations/validation.md)
- [Troubleshooting](docs/troubleshooting/common-issues.md)

## Project Scope

This is a self-hosted learning and experimentation lab, not a production deployment.

- One control-plane node and one worker node.
- The Kibana replica-availability alert was tested; external email or messaging notifications are not configured.
- Some lab Metricbeat configurations disable TLS certificate verification. This is not recommended for production.
- Operational helper scripts are maintained on the lab VMs and are not included in this repository.

---

**Built to explore Kubernetes operations, Linux infrastructure and practical observability with the Elastic Stack.**
