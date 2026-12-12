# CERN Open Data and scientific inference

The [CERN Open Data Portal](https://opendata.cern.ch/) is a public catalog of released particle-physics datasets, software, and documentation. Its collections include reconstructed collision events and simulations from experiments such as CMS and ATLAS. See the [CMS data overview](https://opendata.cern.ch/docs/about-cms) for dataset types and analysis tools.

## Data science connection

Detector readings are used to reconstruct physical quantities. Analysts select events, visualize distributions, compare data with simulations, and account for backgrounds and uncertainty. The portal provides introductory visualization tools and examples for more advanced analyses.

## Connection to PhysAI

PhysAI uses sparse synthetic temperature readings to estimate a hidden parameter, thermal diffusivity. Both settings illustrate inference from indirect measurements. PhysAI’s known synthetic ground truth makes it possible to check parameter recovery directly. CERN collision data and simulated samples provide a separate setting for learning about measurement, selection, and uncertainty.

## Starter exercise

Open **CMS Histograms** from the [portal](https://opendata.cern.ch/). Choose an example distribution, then compare it before and after an available event selection. Record the dataset, selection, and changes in the distribution. Explain how this selection question differs from choosing observation times in PhysAI.

This is an external learning resource. The PhysAI experiments reported in this repository use synthetic heat-equation data.

## Worked example

See the [CMS dimuon selection study](../cern-dimuon-study/README.md) for a reproducible analysis of how a tighter event selection changes the mass distribution.

See also the [Jefferson Lab CLAS angular-coverage study](../jlab-clas-study/README.md), which uses a published cross-section table.
