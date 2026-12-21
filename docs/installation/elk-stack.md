# ELK Stack Installation and Configuration

This page documents the centralized Elastic Stack deployment used by the Kubernetes Observability Lab.

The ELK server receives Kubernetes container logs through Filebeat and stores and indexes observability data in Elasticsearch. Kibana provides the interface for searching, visualizing and monitoring the collected data.

## 1. ELK Server Architecture

| Component | Configuration |
|---|---|
| Hostname | elk-server |
| Operating system | AlmaLinux 10.3 |
| Internal IP | 192.168.100.12 |
| RAM | 6 GB |
| vCPU | 2 |
| Elasticsearch | 9.6.0 |
| Logstash | 9.6.0 |
| Kibana | 9.6.0 |

### Network endpoints

| Service | Port | Purpose |
|---|---:|---|
| Elasticsearch | 9200 | Search and indexing API |
| Logstash Beats input | 5044 | Receives Filebeat events |
| Kibana | 5601 | Web interface |

The services communicate over the internal lab network.

## 2. Data Flow

The lab uses the following log collection pipeline:

1. Filebeat runs as a systemd service on each Kubernetes node.
2. Filebeat reads container logs from `/var/log/containers/`.
3. Filebeat forwards events to Logstash at `192.168.100.12:5044`.
4. Logstash processes incoming Beats events.
5. Logstash sends the events to Elasticsearch over HTTPS.
6. Kibana connects to Elasticsearch to provide search and visualization.

Metricbeat sends metrics directly to Elasticsearch over HTTPS rather than through Logstash.

## 3. Verify Installed Packages

Run these commands on **elk-server**.

Check installed Elastic packages:

```bash
rpm -qa | grep -E 'elasticsearch|logstash|kibana'
```

Check service status:

```bash
sudo systemctl status elasticsearch --no-pager
sudo systemctl status logstash --no-pager
sudo systemctl status kibana --no-pager
```

The deployed Elastic components are version `9.6.0`.

## 4. Elasticsearch

Elasticsearch provides the storage, indexing and search engine for the observability data.

### Important paths

| Purpose | Path |
|---|---|
| Configuration | `/etc/elasticsearch/` |
| Data | `/var/lib/elasticsearch/` |
| Logs | `/var/log/elasticsearch/` |
| HTTP CA certificate used by Logstash | `/etc/logstash/certs/http_ca.crt` |

### Service management

Start Elasticsearch:

```bash
sudo systemctl start elasticsearch
```

Enable it at boot:

```bash
sudo systemctl enable elasticsearch
```

Check status:

```bash
sudo systemctl status elasticsearch --no-pager
```

### Test Elasticsearch

Elasticsearch uses HTTPS in this lab.

Check the API endpoint:

```bash
curl -k -I https://192.168.100.12:9200
```

A response such as `401 Unauthorized` indicates that the HTTPS endpoint is reachable but authentication is required.

For an authenticated check, use the configured Elasticsearch credentials. Do not put passwords directly into documentation or Git.

## 5. Logstash

Logstash receives Beats events from Filebeat and forwards them to Elasticsearch.

### Pipeline configuration

The active pipeline file is:

`/etc/logstash/conf.d/kubernetes.conf`

Its configuration is:

```ruby
input {
  beats {
    port => 5044
  }
}

output {
  elasticsearch {
    hosts => ["https://192.168.100.12:9200"]
    user => "${ES_USER}"
    password => "${ES_PASSWORD}"
    ssl_enabled => true
    ssl_certificate_authorities => ["/etc/logstash/certs/http_ca.crt"]
    index => "k8s-logs-%{+YYYY.MM.dd}"
  }

  stdout {
    codec => rubydebug
  }
}
```

### Pipeline configuration file

The active pipeline configuration is:

`/etc/logstash/pipelines.yml`

```yaml
- pipeline.id: main
  path.config: "/etc/logstash/conf.d/*.conf"
```

### Important configuration details

- Beats input listens on port `5044`.
- Elasticsearch is accessed using HTTPS.
- Authentication uses environment variables.
- The Elasticsearch CA certificate is configured for TLS verification.
- Kubernetes logs are indexed using the `k8s-logs-YYYY.MM.dd` naming pattern.
- The stdout output is useful for observing processed events during lab troubleshooting.

### Validate Logstash configuration

```bash
sudo /usr/share/logstash/bin/logstash \
  --path.settings /etc/logstash \
  --config.test_and_exit
```

### Start and verify Logstash

```bash
sudo systemctl enable --now logstash
sudo systemctl status logstash --no-pager
```

Check whether the Beats port is listening:

```bash
sudo ss -lntp | grep ':5044'
```

## 6. Kibana

Kibana provides the web interface for exploring Elasticsearch data and viewing dashboards.

### Access Kibana

Open this address from a machine that can reach the internal lab network:

`http://192.168.100.12:5601`

### Service management

```bash
sudo systemctl enable --now kibana
sudo systemctl status kibana --no-pager
```

Check the HTTP endpoint:

```bash
curl -I http://192.168.100.12:5601
```

A successful HTTP response indicates that the Kibana web endpoint is responding.

### Dashboard

The lab includes a dashboard named:

**Kubernetes Observability | Modern Dashboard**

It provides a consolidated view of Kubernetes and infrastructure metrics collected by Metricbeat and the associated observability components.

See the [Kibana Dashboard](../configuration/kibana-dashboard.md) documentation for dashboard details.

## 7. Startup Order

The recommended startup order is:

1. Start Elasticsearch.
2. Wait for the Elasticsearch HTTPS endpoint to respond.
3. Start Logstash.
4. Verify that port `5044` is listening.
5. Start Kibana.
6. Verify that port `5601` is responding.

The lab includes a startup script:

`/home/elk-server/elk-stack-startup.sh`

Run it on **elk-server**:

```bash
sudo /home/elk-server/elk-stack-startup.sh
```

The script enables and starts the services in the required order, checks Elasticsearch and Logstash readiness, and then checks Kibana availability.

Its readiness checks verify HTTP or TCP availability; they do not independently prove that authenticated indexing and dashboard queries are working.

## 8. Verify the ELK Stack

Run these commands on **elk-server**.

Check all three services:

```bash
sudo systemctl is-active elasticsearch
sudo systemctl is-active logstash
sudo systemctl is-active kibana
```

Check listening ports:

```bash
sudo ss -lntp | grep -E ':9200|:5044|:5601'
```

Check recent service logs:

```bash
sudo journalctl -u elasticsearch -n 50 --no-pager
sudo journalctl -u logstash -n 50 --no-pager
sudo journalctl -u kibana -n 50 --no-pager
```

## 9. Troubleshooting

### Elasticsearch is not starting

Inspect its logs:

```bash
sudo journalctl -u elasticsearch -n 100 --no-pager
```

Check available memory and disk space:

```bash
free -h
df -h
```

### Logstash is not starting

Validate the pipeline configuration:

```bash
sudo /usr/share/logstash/bin/logstash \
  --path.settings /etc/logstash \
  --config.test_and_exit
```

Inspect service logs:

```bash
sudo journalctl -u logstash -n 100 --no-pager
```

### Filebeat cannot connect to Logstash

Check the Logstash listener:

```bash
sudo ss -lntp | grep ':5044'
```

From each Kubernetes node, test connectivity:

```bash
nc -vz 192.168.100.12 5044
```

### Kibana is unavailable

Check the service:

```bash
sudo systemctl status kibana --no-pager
```

Inspect its logs:

```bash
sudo journalctl -u kibana -n 100 --no-pager
```

## 10. Security Considerations

- Never commit Elasticsearch passwords or other credentials.
- Keep credential environment files protected.
- Do not disable Elasticsearch authentication.
- Preserve certificate verification for production deployments.
- The `curl -k` command is used only as a diagnostic connectivity check and skips certificate verification.
- Restrict access to Elasticsearch, Logstash and Kibana ports to trusted lab systems.
- This is a learning environment; review authentication, TLS and access controls before adapting the configuration for production.
