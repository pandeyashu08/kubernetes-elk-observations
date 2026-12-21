

## Alerting workflow

Rule: **Kubernetes - Deployment Availability Failure** (Elasticsearch query rule using ES|QL). No alert connector is configured, so the alert is visible in Kibana only.

```mermaid
flowchart TD
    A["Deployment: desired replicas"] --> C["ES|QL rule compares the two values"]
    B["Deployment: available replicas"] --> C
    C --> D{"available < desired?"}
    D -- "No" --> E["Healthy: no alert"]
    D -- "Yes" --> F["Alert becomes active in Kibana"]
    F --> G["Replicas become available again"]
    G --> H["Next evaluation: condition no longer true"]
    H --> I["Alert recovers"]
    I --> E
    F -.-> N["No connector configured: no email or other notification"]
```
