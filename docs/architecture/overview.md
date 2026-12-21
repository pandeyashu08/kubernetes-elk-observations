

## Observability data flow

Two independent pipelines run side by side. Logs travel through Logstash. Metrics, including Kubernetes object-state metrics from kube-state-metrics, are sent by Metricbeat directly to Elasticsearch over HTTPS and never pass through Logstash.

![Observability data flow: logging and metrics pipelines](../assets/images/observability-data-flow.svg)
