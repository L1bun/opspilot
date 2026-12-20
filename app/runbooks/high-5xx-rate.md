# High 5xx error rate

**Symptoms:** alert `HighErrorRate`, ingress or app returning 500/502/503.

## Check
1. Was there a deploy in the last 30 min? Check Argo CD history.
2. App logs for stack traces.
3. Downstream dependencies (database, external APIs) - are they slow or down?
4. 502/503 from the ingress often means no ready endpoints: check readiness probes.

## Fix
- Bad release: roll back in Argo CD.
- Dependency down: enable circuit breaker / degrade gracefully, page the owning team.
- Not enough capacity: check HPA max replicas and node capacity.
