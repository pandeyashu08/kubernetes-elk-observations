# Kubernetes Observability Lab

A self-hosted Kubernetes observability lab built with **Kubernetes, kubeadm, containerd and the Elastic Stack** on Fedora KVM/libvirt.

Centralized logging, infrastructure metrics, workload visibility and alerting in one virtualized Linux environment.

## Dashboard

![Kubernetes Observability Dashboard](docs/assets/images/kibana-dashboard-overview.webp)

![Kubernetes Log Analytics](docs/assets/images/kibana-dashboard-logs.webp)

## Architecture

![Observability Data Flow](docs/assets/images/observability-data-flow.svg)

| Pipeline | Data flow |
|---|---|
| Logging | Kubernetes → Filebeat → Logstash → Elasticsearch → Kibana |
| Metrics | Metricbeat → Elasticsearch → Kibana |
| Cluster state | Kubernetes API → kube-state-metrics → Metricbeat → Elasticsearch |

## Key Features

- **Kubernetes:** kubeadm, containerd, Flannel.
- **Logging:** Filebeat → Logstash → Elasticsearch → Kibana.
- **Metrics:** Metricbeat DaemonSet with direct Elasticsearch output.
- **Cluster state:** kube-state-metrics and Metricbeat state collector.
- **Dashboards:** Kibana log and metrics exploration.
- **Alerting:** ES|QL alert for Deployment replica availability.

## Technology Stack

| Component | Version / Technology |
|---|---|
| Host / Virtualization | Fedora / KVM-libvirt |
| Guest OS | AlmaLinux 10.3 |
| Kubernetes | v1.37.4 |
| containerd | 2.4.3 |
| Elastic Stack | 9.6.0 |
| kube-state-metrics | v2.21.0 |
| Networking | Flannel |

**Infrastructure:** 3 VMs — Kubernetes control plane, worker and Elastic Stack server.

## Documentation

**[📚 Complete Project Documentation](https://pandeyashu08.github.io/kubernetes-elk-observations/)**

[Architecture](docs/architecture/overview.md) · [VM Setup](docs/installation/virtual-machines.md) · [Kubernetes](docs/installation/kubernetes.md) · [Elastic Stack](docs/installation/elk-stack.md) · [Kibana](docs/configuration/kibana-dashboard.md) · [Validation](docs/operations/validation.md) · [Troubleshooting](docs/troubleshooting/common-issues.md)

## Notes

- Learning lab, not a production deployment; one control plane and one worker, without HA.
- Replica-availability alert tested in Kibana; no external notification integration.
- Some lab Metricbeat configurations disable TLS certificate verification.
- Operational helper scripts reside on the VMs and are not included in this repository.

---

*Hands-on exploration of Kubernetes operations, Linux infrastructure and Elastic Stack observability.*
