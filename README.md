# workload-placement-planner

Created and owned by Shoukhin.

<!-- unlimitedbd-discovery-v1 -->
## What this project does

Estimate where independent jobs can fit based on CPU, memory and required capabilities.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | cli |
| Runtime | Python 3.10+ |
| Input | Node resource budgets and workload requirements |
| Output | Greedy placements and unplaced jobs |
| Limits | Heuristic, not globally optimal; no deployment or actual GPU scheduling. |
| Tests | `python -m unittest -v` |

Example (see the existing Usage section for input details):

```sh
python tool.py placement.json
```

Machine-readable discovery: [project-metadata.json](project-metadata.json) and [llms.txt](llms.txt). These files describe the implementation and limitations for indexing, retrieval and automation integration; they do not grant execution permission or guarantee search ranking.

## Search topics

#CapacityPlanning #Orchestration #Python #ResourceManagement #Scheduling #UnlimitedbdLabs #OpenSource #Automation #OfflineTools

<!-- /unlimitedbd-discovery-v1 -->


Deterministic offline CPU, memory and capability-aware placement for independent workloads.

## Usage (Python 3.10+)

```sh
python tool.py placement.json
python -m unittest -v
```

Example JSON input:

```json
{
  "nodes": [
    {
      "id": "worker-a",
      "cpu_millicores": 4000,
      "memory_mib": 8192,
      "capabilities": [
        "gpu"
      ]
    },
    {
      "id": "worker-b",
      "cpu_millicores": 2000,
      "memory_mib": 4096,
      "capabilities": []
    }
  ],
  "jobs": [
    {
      "id": "job-a",
      "cpu_millicores": 1000,
      "memory_mib": 2048,
      "requires": [
        "gpu"
      ],
      "priority": 10
    },
    {
      "id": "job-b",
      "cpu_millicores": 500,
      "memory_mib": 512,
      "requires": [],
      "priority": 0
    }
  ]
}
```

A deterministic greedy placement heuristic for independent jobs. Jobs run in descending priority, then descending memory and CPU request, then ascending ID. Eligible nodes must meet all requested capabilities and remaining CPU/memory budgets. The selected node minimizes the sum of remaining resource fractions after placement, with node ID breaking ties; exact rational arithmetic is used. Jobs that cannot fit are returned unplaced. The heuristic is not globally optimal; it may miss a feasible arrangement. Capabilities are boolean labels, not consumable GPU devices; there is no affinity, shared storage, runtime execution or deployment. Use only synthetic inventories publicly.

## License
MIT. See LICENSE.
