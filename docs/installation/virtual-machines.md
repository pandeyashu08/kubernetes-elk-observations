# Virtual Machine Infrastructure

This lab runs on Fedora Workstation using KVM/libvirt. Three AlmaLinux virtual machines provide the Kubernetes cluster and centralized Elastic Stack.

## 1. Host Environment

| Component | Configuration |
|---|---|
| Host OS | Fedora 44 Workstation |
| Hypervisor | KVM/libvirt |
| Guest OS | AlmaLinux 10.3 |
| Virtual networking | libvirt NAT and internal network |

## 2. Virtual Machines

| VM | Role | Internal IP | RAM | vCPU |
|---|---|---|---:|---:|
| k8s-master | Kubernetes control plane | 192.168.100.10 | 2 GB | 2 |
| k8s-worker | Kubernetes worker | 192.168.100.11 | 2 GB | 2 |
| elk-server | Elastic Stack server | 192.168.100.12 | 6 GB | 2 |

Each VM has two VirtIO network interfaces:

- NAT interface (`enp1s0`) for internet access.
- Internal interface (`enp2s0`) for lab communication.

## 3. Network Configuration

### Default NAT Network

| Property | Value |
|---|---|
| Network | default |
| Bridge | virbr0 |
| Gateway | 192.168.122.1 |
| Subnet | 192.168.122.0/24 |
| DHCP range | 192.168.122.2–192.168.122.254 |

### Internal Lab Network

| Property | Value |
|---|---|
| Network | lab-internal |
| Bridge | virbr1 |
| Gateway | 192.168.100.1 |
| Subnet | 192.168.100.0/24 |
| DHCP range | 192.168.100.100–192.168.100.200 |

The internal network carries Kubernetes and observability traffic between the VMs.

## 4. Verify Host Configuration

Run these commands on the Fedora host.

```bash
sudo virsh net-list --all
sudo virsh net-dumpxml lab-internal
sudo virsh list --all
sudo virsh dominfo k8s-master
sudo virsh dominfo k8s-worker
sudo virsh dominfo elk-server
ip -br addr
```

## 5. Verify Guest Networking

Run inside each virtual machine.

```bash
hostnamectl
ip -br addr
ip route
```

Expected internal addresses:

| VM | Internal IP |
|---|---|
| k8s-master | 192.168.100.10 |
| k8s-worker | 192.168.100.11 |
| elk-server | 192.168.100.12 |

### Test Connectivity

From the master:

```bash
ping -c 4 192.168.100.11
ping -c 4 192.168.100.12
```

From the worker:

```bash
ping -c 4 192.168.100.10
ping -c 4 192.168.100.12
```

From the ELK server:

```bash
ping -c 4 192.168.100.10
ping -c 4 192.168.100.11
```

## 6. Operational Notes

- Use internal IP addresses for communication between Kubernetes and the ELK server.
- The NAT network provides outbound internet access.
- The VMs have autostart disabled.
- The ELK server has 6 GB RAM; each Kubernetes node has 2 GB RAM.

## 7. Network Topology

See [Network Topology](../architecture/network-topology.md) for the network diagram.
