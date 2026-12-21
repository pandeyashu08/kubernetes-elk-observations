# Architecture Overview

## Kubernetes cluster architecture

The diagram below shows the two-node Kubernetes cluster, its control-plane components, workloads, networking, and observability agents.

![Kubernetes cluster architecture](../assets/images/kubernetes-architecture.svg)

---

## Observability data flow

Two independent pipelines run side by side. Logs travel through Logstash. Metrics, including Kubernetes object-state metrics from kube-state-metrics, are sent by Metricbeat directly to Elasticsearch over HTTPS and never pass through Logstash.

![Observability data flow: logging and metrics pipelines](../assets/images/observability-data-flow.svg)

---

## Observability component architecture

This diagram shows the main components across the Kubernetes cluster and the Elastic Stack server, including the logging and metrics collection components and their communication paths.

![Observability component architecture](../assets/images/component-architecture.svg)
