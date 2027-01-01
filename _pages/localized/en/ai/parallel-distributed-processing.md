---
layout: single
lang: en
locale: en-US
title: "Parallel and distributed processing: shared memory, MPI and Python multiprocessing"
excerpt: "Learn task partitioning, process synchronization, communication overhead and local/distributed Python examples."
description: "Learn task partitioning, process synchronization, communication overhead and local/distributed Python examples."
permalink: /en/ai/parallel-distributed-processing/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Parallel and distributed computation

Parallel processing executes multiple parts of a task simultaneously. Distributed processing uses independent nodes that communicate to coordinate work. Both support high-performance computing, large data processing and AI training. The historical term "parallel distributed processing" (PDP) is also used in connectionist neural-network models, illustrated here; that use is distinct from process and cluster programming.

![Historical PDP connectionist architecture](https://github.com/user-attachments/assets/bac5f1a9-533e-4667-81d1-9ba4d0b0b2e8)

Image source: [PDP model from Adams (1990)](https://www.researchgate.net/figure/Parallel-distributed-processing-pdp-model-from-Adams-1990-158_fig1_286760498).

## Shared and distributed memory

Shared-memory workers can access common data, whereas distributed-memory workers have independent memory and exchange messages. Benefits include faster processing and scaling to data larger than one worker can handle. Challenges include coordination complexity, communication overhead and load balancing.

Amdahl's law places a limit on fixed-work speedup. If a fraction s is serial, N workers have ideal speedup at most 1/(s+(1-s)/N); overhead can reduce this further. Four workers do not necessarily yield fourfold performance.

## Task partitioning and local processes

1. Divide the job into independent tasks.
2. Assign tasks to workers; balance workload.
3. Process tasks concurrently while controlling access to shared state.
4. Combine outputs and validate the result.

```python
import multiprocessing as mp

def worker(n):
    return n, sum(i*i for i in range(n))

if __name__ == "__main__":
    values = [50000, 100000, 150000, 200000]
    with mp.Pool(4) as pool:
        results = pool.map(worker, values)
    print(results)
    assert results == [worker(n) for n in values]
```

Run as a Python script; the main guard avoids process spawning recursion on platforms that use spawn. The assertion compares parallel output with the serial reference. Time an adequately sized job to see whether multiprocessing overhead is justified.

## Distributed example using MPI

```python
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank, size = comm.Get_rank(), comm.Get_size()
chunks = None
if rank == 0:
    data = [1,2,3,4,5]
    chunks = [data[i::size] for i in range(size)]
local = comm.scatter(chunks, root=0)
total = comm.reduce(sum(local), op=MPI.SUM, root=0)
if rank == 0:
    assert total == 15
    print("Sum:", total)
```

With mpi4py and a supported MPI runtime installed, save the code as sum_mpi.py and run:

```bash
mpiexec -n 4 python sum_mpi.py
```

Each process receives a portion via scatter and contributes a sum through reduce. The root prints 15 regardless of the number of ranks. This illustrates distributed memory even on a single computer; an actual cluster requires MPI configuration across hosts.

## Implementation cautions

Choose partitions based on workload, monitor communication relative to compute, and synchronize only where needed. In AI training, data parallelism exchanges gradients while model parallelism partitions parameters or computation. Network bandwidth and synchronization can dominate scalability, so compare throughput, worker utilization, memory, and correctness against a serial baseline.

## References

- [Python multiprocessing](https://docs.python.org/3/library/multiprocessing.html)
- [mpi4py tutorial](https://mpi4py.readthedocs.io/en/stable/tutorial.html)
