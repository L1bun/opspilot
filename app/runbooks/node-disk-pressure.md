# Node disk pressure

**Symptoms:** alert `NodeFilesystemAlmostOutOfSpace`, pods evicted with `DiskPressure`.

## Check
1. `kubectl describe node <node>` - Conditions section.
2. Large container logs or unused images on the node.

## Fix
- Clean up unused images (`crictl rmi --prune`) or cordon/drain and replace the node.
- Add log rotation limits; move heavy logs to the logging stack.
- Increase root volume size in the EKS node group (Terraform `disk_size`).
