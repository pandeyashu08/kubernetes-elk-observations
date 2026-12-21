

## Startup and recovery order

Run the scripts in this order after an outage. Normally, systemd-enabled services start by themselves after a reboot; the scripts are recovery and verification helpers.

```mermaid
sequenceDiagram
    actor Admin
    participant ELK as elk-server
    participant M as k8s-master
    participant W as k8s-worker
    Admin->>ELK: elk-stack-startup.sh
    ELK-->>Admin: Elasticsearch, Logstash, Kibana started and verified
    Admin->>M: k8s-master-startup.sh
    M-->>Admin: node services (containerd, kubelet) started
    Admin->>W: k8s-worker-startup.sh
    W-->>Admin: node services (containerd, kubelet) started
    Admin->>M: observability-health-check.sh
    M-->>Admin: Kubernetes and ELK connectivity checked
    Note over ELK,W: systemd-enabled services normally start automatically after reboot. The scripts are recovery and verification helpers.
```
