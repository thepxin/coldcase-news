---
noindex: true   # kept for readers, left out of Google (1 Dec 2026 search review)
title: "NVIDIA DGX Spark HPC Developer Kit links four nodes for 512GB of memory"
date: "2026-11-23T14:47:24Z"
description: "NVIDIA introduced the DGX Spark HPC Developer Kit at SC26, a four-node cluster of DGX Spark systems with 512GB of combined memory, on sale now."
tags: ["Tech", "Chips and Silicon"]
desk: "tech"
verdict: ""
status: "report"
then: "NVIDIA introduced the DGX Spark HPC Developer Kit at SC26, a four-node cluster of DGX Spark systems for researchers, academics and developers."
now: "NVIDIA said the kit is on display at SC26 and available for sale, while the NVIDIA HPC SDK playbook is coming soon."
verified: "2026-11-23"
toolkit: "hardware"
checked: "2026-11-23"
sourcing: "approved"
models: ["claude-haiku-5-5", "claude-sonnet-5-5"]
products: ["DGX Spark HPC Developer Kit"]
product_kind: "chips"

sources:
  - outlet: "NVIDIA"
    tier: "A"
    kind: "official"
    date: "2026-11-16"
    title: "NVIDIA DGX Spark Developer Kit Turns a Desk Into a Supercomputing Lab"
    url: "https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/"
social:
  hook: "NVIDIA's DGX Spark HPC Developer Kit links four desktop nodes for 512GB of combined memory, with no network switch to buy."
  x: "NVIDIA's DGX Spark HPC Developer Kit links four desktop nodes for 512GB of combined memory, with no network switch to buy.\n\nEvery line sourced: https://coldcasetech.com/posts/2026-11-23-nvidia-dgx-spark-hpc-developer-kit-four-nodes/\n\n#NVIDIA #DGX"
  instagram: "NVIDIA's DGX Spark HPC Developer Kit links four desktop nodes for 512GB of combined memory, with no network switch to buy.\n\nNVIDIA introduced the DGX Spark HPC Developer Kit at SC26, a four-node cluster of DGX Spark systems with 512GB of combined memory, on sale now.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #nvidia #dgx #dgxspark #hpc #hpcdeveloper #semiconductors #technews #tech"
  tags: ["NVIDIA", "DGX", "DGXSpark", "HPC", "HPCDeveloper"]
  replies: ["Four DGX Spark nodes, each linked to its two neighbors in a ring. NVIDIA says no network switch is needed, and 512GB of combined memory at four nodes.", "NVIDIA says the kit is on display at SC26 and available for sale now. The HPC SDK playbook is listed as coming soon, with no date given.", "NVIDIA says four nodes can run models up to 700B parameters locally with NVFP4. Would a desk-side cluster change how you queue for compute time?"]
  reel: ["NVIDIA introduced the DGX Spark HPC Developer Kit at SC26 on November 16.", "It is a four-node cluster, and NVIDIA says it is available for sale now.", "NVIDIA says four nodes give 512GB of combined memory and 16TB of storage."]
cover:
  image: "https://images.unsplash.com/photo-1544197150-b99a580bb7a8?auto=format&fit=crop&w=1200&q=80"
  alt: "NVIDIA DGX Spark HPC Developer Kit links four nodes for 512GB of memory"
  relative: false
draft: false
---

NVIDIA introduced the DGX Spark HPC Developer Kit on November 16, 2026, at SC26, the annual supercomputing conference held that week in Chicago ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). The kit is a four-node cluster of NVIDIA DGX Spark systems, each linked directly to its two neighbors in a ring ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). The company aims it at researchers, academics and developers who would otherwise wait for time on a shared GPU cluster ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Configuration | Four DGX Spark nodes linked in a ring, no network switch | [NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/) |
| Chip | GB10 Grace Blackwell Superchip | [NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/) |
| Memory and storage | 512GB combined memory and 16TB NVMe at four nodes | [NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/) |
| Availability | On display at SC26 and available for sale | [NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/) |
| Software | NVIDIA HPC SDK playbook coming soon | [NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/) |

## Timeline

- **2026-11-16**: NVIDIA introduced the DGX Spark HPC Developer Kit at SC26 in Chicago ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

## Details (as Reported)

The kit scales from one system to four over NVIDIA ConnectX-7 networking, NVIDIA reports ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). With NVFP4, researchers can deploy models of up to 700B parameters locally across the four systems, such as DeepSeek V4.1 ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). Teams can also develop and debug on their own, saving server hours for production runs and keeping unpublished results and proprietary datasets on premises ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

Among demonstrated four-system workloads, NVIDIA listed LAMMPS with Kokkos for materials simulation and NAMD for molecular dynamics ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). The broader DGX Spark community has validated GROMACS, OpenFOAM, WRF and NVIDIA NIM microservices such as OpenFold3 and Boltz-2, the company adds ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

Kvantify reports running tensor-network simulations of quantum-chemistry circuits with up to 70 qubits and 975 gates on a single DGX Spark ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). The Rubin Lab at IGI at the University of California, Berkeley uses a DGX Spark and the NVIDIA Evo 2 model ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). With no 11-hour cluster queue times, results arrived 15x sooner, NVIDIA notes ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). On a single device, the Hartwig Group at UC Berkeley fit a 120B-class model using NVFP4 quantization for LoRA fine-tuning ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

Buyers can purchase DGX Spark products and cables from OEM partners and through NVIDIA Marketplace ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)). Acer, ASUS, Dell Technologies, GIGABYTE, H3C, HP, Lenovo, MSI and xFusion are the listed partners ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

{{< recommend >}}


## What Is Not Yet Confirmed

- The playbook for building and running the NVIDIA HPC SDK is coming soon, though no release date is given ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).
- Pricing for the kit is not stated ([NVIDIA](https://blogs.nvidia.com/blog/dgx-spark-hpc-developer-kit-sc26/)).

