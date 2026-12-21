# Troubleshooting Common Issues

## 1. Overview

This document records common problems encountered while building and operating the Kubernetes Observability Lab.

The troubleshooting guidance focuses on the actual lab environment:

- Fedora host with KVM/libvirt.
- AlmaLinux 10.3 virtual machines.
- Kubernetes installed using kubeadm.
- containerd as the container runtime.
- Flannel as the pod network.
- Filebeat and Metricbeat for observability data collection.
- Elasticsearch, Logstash and Kibana for log and metrics analysis.

Always inspect the current configuration before applying a corrective action. Avoid repeatedly running installation scripts because some scripts overwrite existing configuration files.

---

## 2. Kubernetes Node Preparation

### Issue: `br_netfilter` module not found

**Symptom**

Running:

```bash
sudo modprobe br_netfilter
```

Returns an error similar to:

```text
modprobe: FATAL: Module br_netfilter not found in directory /lib/modules/...
```

**Cause**

The required kernel module was missing from the installed kernel's module directory.

In this lab, the kernel configuration indicated that bridge netfilter support was configured as a module, but the corresponding module was unavailable in the installed module set.

**Resolution**

Install the matching extra kernel modules package:

```bash
sudo dnf install kernel-modules-extra-$(uname -r)
```

Load the required modules:

```bash
sudo modprobe overlay
sudo modprobe br_netfilter
```

Verify:

```bash
lsmod | grep -E 'overlay|br_netfilter'
```

**Important**

The installed module package must match the running kernel. If the kernel is upgraded, verify that the corresponding modules are available for the new kernel.

### Issue: Kubernetes network forwarding parameters are not configured

**Symptoms**

Kubernetes networking or pod communication may not work as expected.

**Resolution**

Verify the required kernel networking parameters:

```bash
sysctl net.bridge.bridge-nf-call-iptables
sysctl net.bridge.bridge-nf-call-ip6tables
sysctl net.ipv4.ip_forward
```

Expected values:

```text
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward = 1
```

If values are incorrect, inspect the sysctl configuration and correct the relevant settings before restarting affected services.

---

## 3. Kubernetes Cluster Issues

### Issue: Kubernetes nodes show `NotReady`

**Symptoms**

Running:

```bash
kubectl get nodes
```

Shows one or more nodes in `NotReady` state.

**Diagnostic steps**

Check node conditions:

```bash
kubectl describe node NODE_NAME
```

Check system pods:

```bash
kubectl get pods -n kube-system -o wide
```

Check kubelet:

```bash
sudo systemctl status kubelet
```

Check containerd:

```bash
sudo systemctl status containerd
```

Inspect kubelet logs:

```bash
sudo journalctl -u kubelet -n 100 --no-pager
```

**Possible areas to investigate**

- containerd service status.
- kubelet service status.
- CNI plugin availability.
- Node-to-node connectivity.
- Required kernel modules and sysctl parameters.

Do not assume that every `NotReady` condition has the same cause. Use the node conditions and service logs to identify the actual failure.

### Issue: Worker node cannot use `kubectl`

**Symptom**

Running `kubectl` on the worker without a configured kubeconfig may return:

```text
The connection to the server localhost:8080 was refused
```

**Explanation**

The Kubernetes administrative kubeconfig is configured on the control-plane node in this lab. A worker node does not automatically receive the administrator's kubeconfig.

Run cluster administration commands from `k8s-master`.

Do not copy administrative credentials to the worker unless there is a specific requirement and an appropriate access-control plan.

### Issue: Flannel or pod networking is not working

**Diagnostic steps**

Check Flannel pods:

```bash
kubectl get pods -n kube-system -o wide | grep -i flannel
```

Inspect Flannel logs:

```bash
kubectl logs -n kube-system -l app=flannel --tail=100
```

Check node interfaces:

```bash
ip -br address
```

Check routes:

```bash
ip route
```

**Lab-specific configuration**

The lab uses the internal network interface `enp2s0` for Flannel communication.

The Flannel DaemonSet includes:

```text
--iface=enp2s0
```

If networking fails, verify that this interface exists and has the expected internal network address on both Kubernetes nodes.

---

## 4. Filebeat Issues

### Issue: Filebeat configuration test fails

**Diagnostic steps**

Check configuration syntax:

```bash
sudo filebeat test config
```

Inspect the configuration:

```bash
sudo nano /etc/filebeat/filebeat.yml
```

Check service status:

```bash
sudo systemctl status filebeat
```

Inspect logs:

```bash
sudo journalctl -u filebeat -n 100 --no-pager
```

**Resolution**

Correct the reported YAML or configuration issue, then test again:

```bash
sudo filebeat test config
```

Expected result:

```text
Config OK
```

### Issue: Filebeat cannot connect to Logstash

**Symptoms**

Filebeat reports output connection errors or cannot publish events.

**Diagnostic steps**

On the Kubernetes node:

```bash
sudo filebeat test output
```

On elk-server:

```bash
sudo systemctl status logstash
sudo ss -lntp | grep ':5044'
```

Check network connectivity from the Kubernetes node:

```bash
nc -vz 192.168.100.12 5044
```

**Expected configuration**

Filebeat forwards events to:

```text
192.168.100.12:5044
```

Logstash must be running and listening on TCP port `5044`.

### Issue: Kubernetes metadata is missing from Filebeat events

**Diagnostic steps**

Inspect the Filebeat configuration:

```bash
sudo nano /etc/filebeat/filebeat.yml
```

Verify that the Kubernetes metadata processor is configured and that the referenced kubeconfig exists.

Check:

```bash
sudo ls -l /etc/filebeat/kubeconfig
```

Inspect Filebeat logs:

```bash
sudo journalctl -u filebeat -n 100 --no-pager
```

**Lab-specific warning**

The worker Filebeat setup script can overwrite the configuration with a simplified version that does not include `add_kubernetes_metadata` and its kubeconfig settings.

Do not rerun the worker setup script blindly after the metadata configuration has been applied. Review the resulting configuration first.

---

## 5. Metricbeat Issues

### Issue: Metricbeat Kubernetes module configuration does not work

**Symptoms**

Metricbeat pods may run but fail to collect Kubernetes metrics.

**Diagnostic steps**

Check the DaemonSet:

```bash
kubectl get daemonset metricbeat -n kube-system
```

List its pods:

```bash
kubectl get pods -n kube-system -o wide | grep metricbeat
```

Inspect logs:

```bash
kubectl logs -n kube-system POD_NAME --tail=100
```

Replace `POD_NAME` with the actual Metricbeat pod name.

**Lab-specific note**

During troubleshooting, a Metricbeat Kubernetes module path issue was addressed by a dedicated script:

```text
metricbeat/fix-metricbeat-kubernetes.sh
```

The script adjusts the module configuration path and restarts the DaemonSet.

Inspect the script and current ConfigMaps before running it. Do not execute it blindly, especially after making manual configuration changes.

### Issue: kube-state-metrics data is unavailable

**Diagnostic steps**

Check the Deployment:

```bash
kubectl get deployment kube-state-metrics -n kube-system
```

Check the Service:

```bash
kubectl get service kube-state-metrics -n kube-system
```

Check endpoints:

```bash
kubectl get endpoints kube-state-metrics -n kube-system
```

Check the Metricbeat State Deployment:

```bash
kubectl get deployment metricbeat-state -n kube-system
```

Inspect its logs:

```bash
kubectl logs -n kube-system deployment/metricbeat-state --tail=100
```

**Expected endpoint**

```text
kube-state-metrics.kube-system.svc:8080
```

Verify that the Service has available endpoints and that Metricbeat State can reach it.

---

## 6. Elastic Stack Issues

### Issue: Elasticsearch is not running

**Diagnostic steps**

```bash
sudo systemctl status elasticsearch
```

Inspect recent logs:

```bash
sudo journalctl -u elasticsearch -n 100 --no-pager
```

Check whether the HTTPS API port is listening:

```bash
sudo ss -lntp | grep ':9200'
```

Test API reachability:

```bash
curl -k -I https://192.168.100.12:9200
```

An HTTP authentication response can indicate that the API is reachable. It does not prove that authenticated access or indexing is working.

### Issue: Logstash is not receiving Beats data

**Diagnostic steps**

Check Logstash:

```bash
sudo systemctl status logstash
```

Check port 5044:

```bash
sudo ss -lntp | grep ':5044'
```

Inspect Logstash logs:

```bash
sudo journalctl -u logstash -n 100 --no-pager
```

Review the pipeline configuration:

```bash
sudo nano /etc/logstash/conf.d/kubernetes.conf
```

The lab uses a Beats input on port `5044` and sends events to Elasticsearch.

Verify the Filebeat output address, Logstash input port, Elasticsearch endpoint and certificate-authority configuration.

### Issue: Kibana is inaccessible

**Diagnostic steps**

```bash
sudo systemctl status kibana
```

Check the listening port:

```bash
sudo ss -lntp | grep ':5601'
```

Inspect logs:

```bash
sudo journalctl -u kibana -n 100 --no-pager
```

Try accessing:

```text
http://192.168.100.12:5601
```

If Kibana is running but inaccessible remotely, investigate the network path, firewall and Kibana listening configuration.

---

## 7. Data Visibility Issues in Kibana

### Issue: No logs appear in Discover

Check the data flow in order:

1. Verify that Filebeat is active on both Kubernetes nodes.
2. Run `filebeat test output`.
3. Verify that Logstash is active and listening on port `5044`.
4. Inspect Logstash logs for pipeline or Elasticsearch output errors.
5. Verify that Elasticsearch contains recent documents in `k8s-logs-*`.
6. Check the Kibana data view and selected time range.

### Issue: No Metricbeat data appears

Check the data flow in order:

1. Verify the Metricbeat DaemonSet.
2. Verify the Metricbeat State Deployment.
3. Check kube-state-metrics and its Service endpoints.
4. Inspect Metricbeat pod logs.
5. Verify Elasticsearch connectivity.
6. Confirm that recent documents exist in `metricbeat-*`.
7. Check the Kibana data view and selected time range.

**Important**

A running Beat service or pod does not guarantee successful indexing. Verify the actual documents in Elasticsearch.

---

## 8. Startup and Recovery Issues

### Issue: Services are unavailable after a VM reboot

Check the relevant systemd services.

On elk-server:

```bash
sudo systemctl status elasticsearch logstash kibana
```

On Kubernetes nodes:

```bash
sudo systemctl status containerd kubelet filebeat
```

The lab uses systemd-enabled services. The startup scripts are recovery and verification helpers, not a replacement for correct service enablement.

Use the documented recovery sequence in:

`docs/operations/startup-recovery.md`

### Issue: Health-check script reports a failure

Run the health-check script on k8s-master:

```bash
sudo ./observability-health-check.sh
```

Check the reported component individually.

The script checks Kubernetes status, local services and connectivity to ELK ports. A successful TCP port check only confirms network reachability; it does not prove that Elasticsearch is indexing data or that Kibana dashboards are populated.

---

## 9. Useful Diagnostic Commands

### Kubernetes

```bash
kubectl get nodes -o wide
kubectl get pods -A -o wide
kubectl get events -A --sort-by=.metadata.creationTimestamp
kubectl describe node NODE_NAME
```

### Linux services

```bash
sudo systemctl --failed
sudo systemctl status SERVICE_NAME
sudo journalctl -u SERVICE_NAME -n 100 --no-pager
```

### Network

```bash
ip -br address
ip route
ping -c 4 192.168.100.12
nc -vz 192.168.100.12 5044
```

### Listening ports

```bash
sudo ss -lntp
```

---

## 10. Troubleshooting Best Practices

- Read the error message before changing configuration.
- Check service status and logs before restarting services.
- Verify the actual interface names and IP addresses.
- Check configuration syntax before restarting affected services.
- Avoid rerunning setup scripts without reviewing their effects.
- Do not expose Elasticsearch credentials, kubeconfigs, private keys or tokens in documentation.
- Verify data ingestion independently of service availability.
- Record the cause and resolution of any new issue in this document.

## 11. Related Documentation

- [Virtual Machine Installation](../installation/virtual-machines.md)
- [Kubernetes Installation](../installation/kubernetes.md)
- [ELK Stack Installation](../installation/elk-stack.md)
- [Filebeat Configuration](../configuration/filebeat.md)
- [Metricbeat Configuration](../configuration/metricbeat.md)
- [kube-state-metrics Configuration](../configuration/kube-state-metrics.md)
- [Kibana Dashboard](../configuration/kibana-dashboard.md)
- [Startup and Recovery](../operations/startup-recovery.md)
- [Lab Validation](../operations/validation.md)
