# Kubernetes Cluster Installation

This page documents the Kubernetes cluster deployed using kubeadm and containerd on two AlmaLinux virtual machines.

The cluster consists of one control-plane node and one worker node.

## 1. Cluster Architecture

| Component | Configuration |
|---|---|
| Kubernetes distribution | kubeadm |
| Kubernetes version | v1.37.4 |
| Container runtime | containerd 2.4.3 |
| Operating system | AlmaLinux 10.3 |
| CNI plugin | Flannel v0.28.11 |
| Pod network | 10.244.0.0/16 |
| Service network | 10.96.0.0/12 |
| Cluster DNS domain | cluster.local |

### Node configuration

| Node | Role | Internal IP | vCPU | RAM |
|---|---|---|---:|---:|
| k8s-master | Control plane | 192.168.100.10 | 2 | 2 GB |
| k8s-worker | Worker | 192.168.100.11 | 2 | 2 GB |

## 2. Prepare Both Kubernetes Nodes

Perform the following preparation on **both k8s-master and k8s-worker**.

### 2.1 Verify the operating system and kernel

```bash
cat /etc/os-release
uname -r
hostnamectl
```

### 2.2 Disable swap

Kubernetes requires swap to be disabled unless explicitly configured to support it.

```bash
sudo swapoff -a
```

Check:

```bash
swapon --show
free -h
```

For persistent configuration, inspect `/etc/fstab` and disable the active swap entry there.

### 2.3 Load required kernel modules

The cluster uses the overlay and bridge networking modules.

```bash
sudo modprobe overlay
sudo modprobe br_netfilter
```

Verify:

```bash
lsmod | grep -E 'overlay|br_netfilter'
```

**Important: br_netfilter issue encountered**

During initial preparation, `modprobe br_netfilter` failed because the module was missing from the installed kernel module directory.

The issue was resolved by installing the matching extra kernel modules package:

```bash
sudo dnf install -y kernel-modules-extra-$(uname -r)
```

Then load the module again:

```bash
sudo modprobe br_netfilter
```

If the package is unavailable, check the enabled repositories and whether a matching package exists for the running kernel before proceeding.

### 2.4 Configure persistent kernel modules

Create the module configuration:

```bash
sudo tee /etc/modules-load.d/k8s.conf
```

Add:

```text
overlay
br_netfilter
```

Save the file and exit.

### 2.5 Configure network sysctl parameters

Create the configuration:

```bash
sudo nano /etc/sysctl.d/k8s.conf
```

Add:

```text
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward = 1
```

Apply the settings:

```bash
sudo sysctl --system
```

Verify:

```bash
sysctl net.bridge.bridge-nf-call-iptables
sysctl net.bridge.bridge-nf-call-ip6tables
sysctl net.ipv4.ip_forward
```

Expected values: `1` for all three parameters.

## 3. Install and Configure containerd

Perform these steps on both Kubernetes nodes.

Install containerd using the configured Docker CE repository:

```bash
sudo dnf install -y containerd.io
```

Generate the default configuration:

```bash
sudo mkdir -p /etc/containerd
sudo containerd config default | sudo tee /etc/containerd/config.toml
```

Configure the systemd cgroup driver.

Edit:

```bash
sudo nano /etc/containerd/config.toml
```

Locate the `SystemdCgroup` setting under the runc runtime options and set:

```toml
SystemdCgroup = true
```

Restart and enable containerd:

```bash
sudo systemctl enable --now containerd
sudo systemctl restart containerd
```

Verify:

```bash
systemctl status containerd --no-pager
containerd --version
```

## 4. Install Kubernetes Components

Perform these steps on both nodes.

The Kubernetes repository is configured for the v1.37 stable release.

Repository configuration:

```text
https://pkgs.k8s.io/core:/stable:/v1.37/rpm/
```

Install the Kubernetes components:

```bash
sudo dnf install -y kubelet kubeadm kubectl
```

Enable and start kubelet:

```bash
sudo systemctl enable --now kubelet
```

Verify installed versions:

```bash
kubelet --version
kubeadm version
kubectl version --client
```

The installed cluster components are version `v1.37.4`.

## 5. Initialize the Control Plane

Perform this section only on **k8s-master**.

The cluster uses:

- Control-plane address: `192.168.100.10`
- Pod network CIDR: `10.244.0.0/16`
- Service network CIDR: `10.96.0.0/12`
- Cluster DNS domain: `cluster.local`

The kubeadm configuration uses the `kubeadm.k8s.io/v1beta4` API.

Initialize the control plane using the cluster's configured kubeadm settings. For a fresh installation with the same network parameters, the basic initialization command is:

```bash
sudo kubeadm init \
  --apiserver-advertise-address=192.168.100.10 \
  --pod-network-cidr=10.244.0.0/16
```

**Important:** Do not rerun `kubeadm init` on an already initialized cluster. The command above is for a fresh cluster, not routine recovery.

After successful initialization, configure kubectl for the administrative user:

```bash
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

Verify API readiness:

```bash
kubectl get --raw=/readyz
```

## 6. Join the Worker Node

Perform this section on **k8s-master**.

Generate a worker join command:

```bash
sudo kubeadm token create --print-join-command
```

Copy the generated command and execute it on **k8s-worker** with sudo.

Do not publish or commit the join token. It is a cluster credential.

Verify the node registration from the master:

```bash
kubectl get nodes -o wide
```

## 7. Configure Flannel Networking

Install the Flannel CNI plugin using the cluster's Flannel manifest.

The deployed configuration uses:

| Setting | Value |
|---|---|
| Flannel version | v0.28.11 |
| Backend | VXLAN |
| Pod network | 10.244.0.0/16 |
| Interface | enp2s0 |

The Flannel DaemonSet uses these arguments:

```text
--ip-masq
--kube-subnet-mgr
--iface=enp2s0
```

The `enp2s0` interface is selected because it carries traffic on the internal lab network.

Verify Flannel:

```bash
kubectl get pods -n kube-flannel -o wide
```

Check the actual namespace if necessary:

```bash
kubectl get pods -A | grep -i flannel
```

## 8. Verify the Kubernetes Cluster

Run these commands on **k8s-master**.

### Check node status

```bash
kubectl get nodes -o wide
```

Both nodes should eventually report `Ready`.

### Check system pods

```bash
kubectl get pods -A -o wide
```

### Check cluster information

```bash
kubectl cluster-info
kubectl get componentstatuses
```

Note: `kubectl get componentstatuses` is deprecated in modern Kubernetes releases. Prefer the API readiness check below.

```bash
kubectl get --raw=/readyz
```

### Check kubeadm configuration

```bash
kubectl get configmap kubeadm-config -n kube-system -o yaml
```

## 9. Deploy a Test Application

The lab includes an NGINX test deployment with two replicas.

Check the deployment:

```bash
kubectl get deployments -A
```

Check its pods:

```bash
kubectl get pods -A -o wide | grep nginx
```

The test deployment should show two available replicas.

## 10. Troubleshooting

### br_netfilter module missing

Error:

```text
modprobe: FATAL: Module br_netfilter not found
```

Resolution:

```bash
sudo dnf install -y kernel-modules-extra-$(uname -r)
sudo modprobe br_netfilter
```

### Worker node is NotReady

Check services on the worker:

```bash
sudo systemctl status containerd kubelet
```

Inspect kubelet logs:

```bash
sudo journalctl -u kubelet -n 100 --no-pager
```

Check Flannel pods from the master:

```bash
kubectl get pods -A | grep -i flannel
```

### kubectl connection refused on the worker

The worker node does not automatically have the control-plane administrative kubeconfig.

Run cluster-wide kubectl commands from the master using `/etc/kubernetes/admin.conf`, rather than assuming that kubectl on the worker is configured as an administrator.

## 11. Important Security Notes

- Never commit kubeadm join tokens or administrative kubeconfig files.
- Restrict access to `/etc/kubernetes/admin.conf`.
- Keep Kubernetes package versions consistent across nodes.
- The lab configuration is intended for learning and testing, not production deployment.
