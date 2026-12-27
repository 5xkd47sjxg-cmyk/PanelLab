* PanelLab | Stata 18 | Synthetic data only
* Run the whole file. No downloads, add-ons or file writes.
version 18
preserve
clear
quietly set obs 120
generate long firm = ceil(_n/6)
bysort firm: generate int year = 2015 + _n
generate byte treated = firm <= 10
generate byte post = year >= 2019
generate byte policy = treated * post
generate double y = .2*firm + .06*(year-2016) + .5*policy + sin(year*firm)/5

isid firm year
xtset firm year
* Cell means, ordered by group and period
table treated post, statistic(mean y) nformat(%9.6f)
quietly summarize y if treated & post, meanonly
local pl_did = r(mean)
quietly summarize y if treated & !post, meanonly
local pl_did = `pl_did' - r(mean)
quietly summarize y if !treated & post, meanonly
local pl_did = `pl_did' - r(mean)
quietly summarize y if !treated & !post, meanonly
local pl_did = `pl_did' + r(mean)

* Firm and year fixed effects, standard errors clustered by firm
xtreg y policy i.year, fe vce(cluster firm)
display "DID (means): " %9.6f `pl_did'
display "DID (FE):    " %9.6f _b[policy]
assert abs(_b[policy] - `pl_did') < 1e-8
restore
display "PanelLab: PASS"
