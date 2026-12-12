# CMS dimuon selection study

## Analysis plan

The sample is [CERN Open Data record 5208](https://opendata.cern.ch/record/5208), an educational release with 10,000 preselected CMS dimuon events from 2011. The sample already requires both muons to have transverse momentum above 20 GeV, absolute pseudorapidity below 2.1, and invariant mass between 60 and 120 GeV.

Reconstruct invariant mass from the two muons’ momenta and compare the released sample with the subset where both muons have transverse momentum greater than 30 GeV. Use the same bins from 60 to 120 GeV for both histograms. Within the fixed 80–100 GeV region, report the median mass as a location measure and the interquartile range as a width measure. Report retained event counts and paired 95% bootstrap intervals for the subset-minus-baseline differences, resampling events with seed 5208 and 2,000 replicates.

The prediction is that the tighter threshold will reduce event count while leaving the central mass location near 91 GeV. Width and the direction of any shift are exploratory. Because both samples come from an educational selection, the exercise cannot establish a precision Z mass, physical resonance width, or detector efficiency.

This first comparison fixes the selection threshold before examining the CSV. A later threshold scan would be exploratory.
