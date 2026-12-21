

## Logical network topology

The Fedora host runs two libvirt networks. The `default` network (bridge `virbr0`, 192.168.122.1/24) uses NAT through the host's Wi-Fi interface `wlp3s0`. The `lab-internal` network (bridge `virbr1`, 192.168.100.0/24, gateway 192.168.100.1) is isolated and carries the lab traffic. Each VM has two virtio NICs, one on each network.

![Logical network topology of the Kubernetes Observability Lab](../assets/images/network-topology.svg)
