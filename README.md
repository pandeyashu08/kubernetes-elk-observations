# Kubernetes Observability Lab

A self-hosted Kubernetes observability environment built with **Kubernetes, kubeadm, containerd and the Elastic Stack**, running on Fedora with KVM/libvirt.

Centralized logging, infrastructure metrics, Kubernetes workload visibility and alerting — brought together in one virtualized Linux lab.

## Dashboard Preview

\<p align="center">   \<img src="docs/assets/images/kibana-dashboard-overview\.webp" alt="Kubernetes Observability Dashboard" width="100%">   \<em>Cluster overview — Kibana observability dashboard\</em> \</p>

\<p align="center">   \<img src="docs/assets/images/kibana-dashboard-logs.webp" alt="Kubernetes Log Analytics" width="100%">   \<em>Log analytics — event activity and node-level log distribution\</em> \</p>

## Architecture

\<p align="center">   \<img src="docs/assets/images/observability-data-flow\.svg" alt="Observability Data Flow" width="100%"> \</p>

| Pipeline          | Data flow                                                        |
| ----------------- | ---------------------------------------------------------------- |
| **Logging**       | Kubernetes → Filebeat → Logstash → Elasticsearch → Kibana        |
| **Metrics**       | Metricbeat → Elasticsearch → Kibana                              |
| **Cluster state** | Kubernetes API → kube-state-metrics → Metricbeat → Elasticsearch |

## What the Lab Demonstrates

- Kubernetes cluster deployment using **kubeadm, containerd and Flannel**.
- Centralized container and node log collection using **Filebeat and Logstash**.
- Infrastructure and Kubernetes metrics collection using **Metricbeat**.
- Workload and object-state monitoring using **kube-state-metrics**.
- Kibana dashboards for log and metrics exploration.
- An **ES|QL-based alert** for Deployment replica availability.

## Technology Stack

| Component         | Technology                 |
| ----------------- | -------------------------- |
| Host              | Fedora Linux               |
| Virtualization    | KVM / libvirt              |
| Guest OS          | AlmaLinux 10.3             |
| Kubernetes        | v1.37.4                    |
| Container runtime | containerd 2.4.3           |
| Pod networking    | Flannel                    |
| Observability     | Elastic Stack 9.6.0        |
| Metrics source    | kube-state-metrics v2.21.0 |

**Infrastructure:** Three virtual machines — Kubernetes control plane, Kubernetes worker and Elastic Stack server.

## Documentation

The project documentation covers architecture, installation, configuration, operations, validation and troubleshooting.

[**📚 Open the Complete Project Documentation**](https://pandeyashu08.github.io/kubernetes-elk-observations/)

| Guide                                                      | Description                     |
| ---------------------------------------------------------- | ------------------------------- |
| [Architecture](docs/architecture/overview.md)              | System design and data flow     |
| [VM Setup](docs/installation/virtual-machines.md)          | Virtual machine infrastructure  |
| [Kubernetes Setup](docs/installation/kubernetes.md)        | Cluster installation            |
| [Elastic Stack Setup](docs/installation/elk-stack.md)      | Logging and observability stack |
| [Kibana Dashboard](docs/configuration/kibana-dashboard.md) | Dashboards and log exploration  |
| [Validation](docs/operations/validation.md)                | Lab health checks               |
| [Troubleshooting](docs/troubleshooting/common-issues.md)   | Issues and solutions            |

## Scope and Limitations

- Self-hosted learning and experimentation lab, not a production deployment.
- One control-plane node and one worker node; no high availability.
- The replica-availability alert was tested in Kibana. External email or messaging notifications are not configured.
- Some lab Metricbeat configurations disable TLS certificate verification; this is not recommended for production.
- Operational helper scripts are maintained on the lab VMs and are not included in the repository.

---

*Built to explore Kubernetes operations, Linux infrastructure and practical observability with the Elastic Stack.*
