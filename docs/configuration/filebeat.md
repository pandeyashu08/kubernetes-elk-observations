# Filebeat Configuration

Filebeat is used to collect Kubernetes container logs from the master and worker nodes and forward them to the centralized Logstash server.

In this lab, Filebeat runs as a systemd service on both Kubernetes nodes rather than as a Kubernetes DaemonSet.

## 1. Architecture

| Component | Configuration |
|---|---|
| Software | Filebeat |
| Version | 9.6.0 |
| Deployment | systemd service |
| Master node | k8s-master |
| Worker node | k8s-worker |
| Log source | `/var/log/containers/*.log` |
| Logstash server | 192.168.100.12 |
| Logstash port | 5044 |

Data flow:

1. Kubernetes writes container logs to the node's log directories.
2. Filebeat reads container log files.
3. Filebeat parses container log formats.
4. Host and Kubernetes metadata processors enrich events.
5. Filebeat forwards events to Logstash.
6. Logstash sends events to Elasticsearch.

## 2. Configuration Location

The Filebeat configuration file on both nodes is:

`/etc/filebeat/filebeat.yml`

The service is managed through systemd.

Check the service:

```bash
sudo systemctl status filebeat --no-pager
```

Check the installed version:

```bash
filebeat version
```

## 3. Active Configuration

The audited configuration on both nodes uses a filestream input.

Important settings:

| Setting | Value |
|---|---|
| Input type | filestream |
| Input ID | kubernetes-container-logs |
| Log path | `/var/log/containers/*.log` |
| Parser | container |
| Host metadata | Enabled |
| Kubernetes metadata | Enabled |
| Logstash output | 192.168.100.12:5044 |

The node-specific configuration identifies the node as `k8s-master` or `k8s-worker`.

### Configuration example

The following illustrates the principal settings. Preserve the existing working configuration when making changes.

```yaml
filebeat.inputs:
  - type: filestream
    id: kubernetes-container-logs
    paths:
      - /var/log/containers/*.log
    parsers:
      - container:
          stream: all
          format: auto

processors:
  - add_host_metadata: ~

  - add_kubernetes_metadata:
      host: ${NODE_NAME}
      kube_config: /etc/filebeat/kubeconfig
      default_indexers.enabled: true
      default_matchers.enabled: true
      matchers:
        - logs_path:
            logs_path: /var/log/containers/

output.logstash:
  hosts: ["192.168.100.12:5044"]
```

**Note:** This is a representative configuration of the audited settings, not a replacement for the complete live configuration. Inspect the existing file before editing because it may contain additional settings.

## 4. Verify Filebeat Configuration

Run on both Kubernetes nodes.

Validate the configuration:

```bash
sudo filebeat test config -e
```

Expected result:

```text
Config OK
```

Test the Logstash connection:

```bash
sudo filebeat test output -e
```

Check the service:

```bash
sudo systemctl is-active filebeat
```

## 5. Start and Manage Filebeat

Run on both nodes.

Enable Filebeat at boot:

```bash
sudo systemctl enable filebeat
```

Start Filebeat:

```bash
sudo systemctl start filebeat
```

Restart after configuration changes:

```bash
sudo systemctl restart filebeat
```

Check service status:

```bash
sudo systemctl status filebeat --no-pager
```

## 6. Inspect Filebeat Logs

Check recent service logs:

```bash
sudo journalctl -u filebeat -n 100 --no-pager
```

Follow logs in real time:

```bash
sudo journalctl -u filebeat -f
```

Look for connection and publishing errors:

```bash
sudo journalctl -u filebeat --no-pager | grep -Ei 'error|failed|timeout|publish'
```

## 7. Verify Logstash Connectivity

The Logstash Beats input listens on:

`192.168.100.12:5044`

Run this on both Kubernetes nodes:

```bash
nc -vz 192.168.100.12 5044
```

A successful TCP connection confirms network reachability. It does not independently verify successful event delivery or indexing.

## 8. Verify Log Collection

Check that container logs exist:

```bash
sudo ls -lah /var/log/containers/
```

Check the Filebeat service:

```bash
sudo systemctl is-active filebeat
```

On the ELK server, inspect Logstash logs:

```bash
sudo journalctl -u logstash -n 100 --no-pager
```

Use Kibana or an authenticated Elasticsearch query to verify that documents are arriving in the `k8s-logs-*` indices.

## 9. Troubleshooting

### Filebeat configuration errors

Validate the configuration:

```bash
sudo filebeat test config -e
```

Inspect the reported line and correct the YAML indentation or invalid settings.

### Filebeat cannot connect to Logstash

Check the Logstash service on elk-server:

```bash
sudo systemctl status logstash --no-pager
sudo ss -lntp | grep ':5044'
```

Check connectivity from the Kubernetes node:

```bash
nc -vz 192.168.100.12 5044
```

### No Kubernetes metadata

Check that the kubeconfig file exists:

```bash
sudo ls -l /etc/filebeat/kubeconfig
```

Inspect Filebeat logs:

```bash
sudo journalctl -u filebeat -n 100 --no-pager
```

Check Kubernetes API connectivity and the permissions associated with the kubeconfig.

### Filebeat service is not running

```bash
sudo systemctl restart filebeat
sudo systemctl status filebeat --no-pager
```

## 10. Important Notes

- Filebeat runs as a systemd service on both Kubernetes nodes.
- Filebeat sends logs to Logstash, not directly to Elasticsearch.
- Metricbeat uses a separate data collection path.
- Do not overwrite the working Filebeat configuration with an incomplete example.
- Protect kubeconfig files and credentials.
- Keep backups before modifying the configuration.
