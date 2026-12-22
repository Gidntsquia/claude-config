# Re-roll against noisy card values, and shrinking thin cells (online, 0.5.17)

Answers: does taking the best of noisy card scores bias the re-roll call, how to correct it, what threshold a re-roll decision should use, does shrinking thin hero-item cells beat one L2 penalty, formulas for posterior-mean shrinkage.

Online researcher pass of 2026-12-16, about 9:12 to 9:13 AM ET. "Snippet" or "not opened" marks a page not read in full.

## Optimizer's curse

- Smith and Winkler 2006 (Management Science 52(3):311-322, DOI 10.1287/mnsc.1050.0451): picking the alternative with the highest estimate gives a true value that usually falls short of the estimate, even when every estimate is unbiased. Remedy: rank and choose by Bayesian posterior means, which pull high estimates down. Their 2007 correction says the expected disappointment in Figure 3 was understated. Sources: https://ideas.repec.org/a/inm/ormnsc/v52y2006i3p311-322.html ; https://jimsmith.host.dartmouth.edu/wp-content/uploads/2022/04/pds_correction.pdf (summary from search) ; https://www.lesswrong.com/posts/5gQLrJr2yhPzMCcni/the-optimizer-s-curse-and-how-to-beat-it
- Bias size, from Russell and Norvig 2009 as quoted on LessWrong: with k options of true value 0 and error SD 1, disappointment averages about 0.85 SD for k = 3 and about 2 SD for k = 30.
- Unverified: the paper's own proposition, posterior-mean formula and Figure 3 values. `WebFetch https://www.gwern.net/doc/statistics/decision/2006-smith.pdf` downloaded a PDF whose text extraction gave unreadable glyphs; reading by pages failed with "pdftoppm is not installed".

## Expected maximum of k normal errors

In SE units: k=2 0.5642 (1/sqrt(pi)); k=3 0.8463 (3/(2 sqrt(pi))); k=4 1.0294; k=5 1.163. At SE 0.0386: 0.0218, 0.0327, 0.0397, 0.0449. For k=3 the bias is 0.8463 times the SE (0.0423 at SE 0.05, 0.0846 at SE 0.10). This is the bias when the three true values are equal; it is smaller when they are spread apart. Computed by numerical integration and checked against the k=2 closed form and the k=3 value above; tables in Harter 1961 (https://search.r-project.org/CRAN/refmans/EnvStats/html/evNormOrdStats.html).

## Shrinkage formulas

- Normal-normal with unequal variances: X_i ~ N(theta_i, A_i), theta_i ~ N(mu, lambda). Posterior mean = (1 - B_i) X_i + B_i mu, B_i = A_i / (A_i + lambda). A_i is the cell's sampling variance (SE squared), lambda the between-cell variance; mu and lambda are estimated from the X_i by maximum likelihood or method of moments. Cells with larger variance are pulled harder. Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC4816092 (on 2005 MLB batting it finds classical assumptions violated; its URE estimators reach about 0.41 to 0.42 of the naive error).
- James-Stein: theta = (1 - (m-2) sigma^2 / ||Y||^2) Y for m >= 3 (https://en.wikipedia.org/wiki/James%E2%80%93Stein_estimator). Efron and Morris 1975 (JASA 70:311-319) apply it to 18 players' first 45 at-bats (paper found, not opened).
- Unverified: the beta-binomial batting-average form (x + alpha0)/(n + alpha0 + beta0). `WebFetch http://varianceexplained.org/r/empirical_bayes_baseball/` failed with "Hostname/IP does not match certificate's altnames".

## Published work on a re-roll or redraw decision

Thin. Krieger and Samuel-Cahn 2012, "The noisy secretary problem" (J. Appl. Prob. 49(3):821-837): with noisy values the optimal stopping rule changes. A FLAIRS paper (Furman) gives a framework for the Magic Arena mulligan. Hearthstone and Magic mulligan guides are community analysis. None corrects for estimation noise in the values; no peer-reviewed treatment of a redraw against estimated card values was found. All from search abstracts.

## Bayesian optimisation

Frazier's tutorial: with noisy measurements the incumbent should be the largest posterior mean, not the best observed value (https://ar5iv.labs.arxiv.org/html/1807.02811). Expected improvement: EI = [Delta]+ + sigma phi(Delta/sigma) - |Delta| Phi(-|Delta|/sigma), Delta = mu(x) - f*. arXiv 2310.05166 notes standard noisy EI ignores the incumbent's own uncertainty and corrects it with the covariance between candidate and incumbent.

## Answer A: corrections for "best held against expected best of a fresh draw"

1. Shrink every card score to its posterior mean (B_i = SE_i^2 / (SE_i^2 + lambda), toward the item term), then take the maximum on both sides. Needs a per-cell SE (the bootstrap gives them) and lambda (method of moments from the bootstrap SEs and the spread of the fitted terms). No refit.
2. Subtract the order-statistic bias (0.8463 times SE for three equal-SE cards). Crude: assumes equal true values.
3. Compare the two sides inside each bootstrap replicate (a paired difference). Needs the stored bootstrap refits.

The researcher's own reasoning, not from a source: the best card now is also the maximum of three noisy estimates, so the curse hits both sides alike when the SEs match; the net bias comes only from SE differences between the held cards and the cards fresh draws reach. The idea that the re-roll side alone reads too high holds only in that form.

Researcher's recommendation: (1), posterior means from the bootstrap SEs, because it is the published remedy and fits a model with per-term SEs and no stored posterior.

## Answer B: shrinking thin cells against one L2 value

- A single ridge penalty is the random-effects model with one common variance and shrinks toward 0. With hero-item terms on top of item terms, shrinking toward 0 lands on the item term, so the current model already pools hero-item cells toward the item, and already pulls thin cells harder through the likelihood's curvature.
- The documented gain is a separate penalty per term group, estimated by empirical Bayes or marginal likelihood: GRridge reports clear prediction gains over one logistic ridge penalty; "Think before you shrink" (arXiv 2301.09890) reports gains from per-group penalties. Gelman, Hill and Yajima: multilevel partial pooling makes comparisons conservative without widening intervals.
- Sources: https://ar5iv.labs.arxiv.org/html/1411.3496 ; https://ar5iv.labs.arxiv.org/html/2301.09890 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC3606101 ; https://arxiv.org/abs/0907.2478

Researcher's recommendation: one L2 penalty per term group (hero-item, item-round, Enhanced), tuned on Tune or by marginal likelihood.

## Answer C: the threshold rule

- Bayes decision theory takes the action with the lowest posterior expected loss: with symmetric loss, re-roll when the posterior mean of (expected best after less best now) is above 0, with no SE multiple. A multiple of the SE of the difference is a significance test; no source treats it as the decision-optimal rule. Asymmetric costs move the threshold to a posterior quantile.
- Here the costs are mostly already in the values once both sides are posterior means. A positive margin is warranted only for a cost outside the model, such as the re-roll used up.
- Sources: https://en.wikipedia.org/wiki/Bayes_estimator ; https://mathworld.wolfram.com/BayesDecisionRule.html ; the Frazier tutorial above.

Researcher's recommendation: posterior-mean comparison with a cost-of-error margin (the option value of the re-roll kept); a fixed multiple of the median SE has no support in the sources.

Unverified: Smith and Winkler's own threshold discussion and Efron and Morris's exact shrink constant; both PDFs found by search, not read, budget.
