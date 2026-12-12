# CERN dimuon selection study

How does an additional event selection change a reconstructed mass distribution? This project follow-up uses the [2011 CMS dimuon educational sample](https://opendata.cern.ch/record/5208). It uses the two measured muon momenta to reconstruct their combined invariant mass and compare the released sample with a subset requiring both muons to have transverse momentum above 30 GeV.

[Protocol recorded before analysis](PROTOCOL.md) · [Output and intervals](results/summary.json)

![Normalized CMS dimuon mass by event selection](results/dimuon-selection.png)

| Selection | Total events | Events in 80–100 GeV | Median mass in region | IQR in region |
| --- | ---: | ---: | ---: | ---: |
| Released sample | 10,000 | 8,259 | 90.679 GeV | 3.424 GeV |
| Both muons above 30 GeV | 6,397 | 5,896 | 90.817 GeV | 3.236 GeV |

The tighter cut retained **64.0%** of events. The median rose by 0.138 GeV (paired bootstrap 95% interval 0.092 to 0.178 GeV), and the interquartile range narrowed by 0.188 GeV (interval −0.259 to −0.120 GeV). The histogram is normalized separately for each selection, so its height reflects shape rather than the number of retained events.

The changes describe this preselected educational sample. The median and IQR are descriptive statistics, and the intervals quantify event-resampling uncertainty only. The study does not estimate the physical Z width or detector efficiency.

## Reproduce

From the PhysAI repository root:

```sh
uv sync --locked
curl --fail --location https://opendata.cern.ch/record/5208/files/Zmumu.csv -o Zmumu.csv
uv run --locked python docs/cern-dimuon-study/analyze_dimuons.py Zmumu.csv results/cern-dimuon
```

The analysis verifies the CERN Adler-32 checksum and records the input SHA-256. The mass calculation was checked for equal and opposite momenta, identical four-vectors, and invariance to swapping the two muons. Cite Thomas McCauley, *Z to two muons from 2011*, CERN Open Data Portal record 5208 (CC0).

In PhysAI’s heat study, changing the measurement times changes the information available for estimating diffusivity. Here the measurements have already been made, and changing which events are retained changes the reconstructed distribution. The two studies show different ways a data selection decision can affect an inference. This follow-up is recorded as project work. Independent student contributions can be documented separately.
