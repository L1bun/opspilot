# Pod OOMKilled / CrashLoopBackOff from memory

**Symptoms:** pod restarts, last state `OOMKilled`, exit code 137, alert `KubePodCrashLooping`.

## Check
1. `kubectl describe pod <pod> -n <ns>` - look at Last State and memory limits.
2. `kubectl top pod <pod> -n <ns>` - compare usage to the limit.
3. Grafana > "Pod resources" dashboard, memory panel for the last 6h.

## Fix
- Short term: raise `resources.limits.memory` in the Helm values and let Argo CD sync.
- If memory grows steadily after a release, it's probably a leak. Roll back in Argo CD.
- For JVM apps set `-XX:MaxRAMPercentage=75` so the heap fits inside the container limit.
