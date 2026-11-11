# Turning client work into a publishable paper

A completed engagement is the best material a consultancy has and the easiest to mishandle. This covers consent, anonymisation, and what to do when the headline number is missing.

## Start by sorting the parties

A proposal or project file usually names more than one organisation, and they are not in the same position.

| Party | Treatment |
|---|---|
| **The client whose work you are reporting** | Nameable **only** with written permission. Default to anonymised. |
| **A prospect the source document was written for** | Never nameable. A live bid is not a reference. |
| **Vendors and tools** | Genericise unless the paper is explicitly about them. |
| **Named individuals** | Only with their own agreement, separate from the company's. |

The second row is the one that gets missed. A technical proposal written *for* Bank A, citing work done *at* Bank B, must not name Bank A at all — they have awarded nothing, and publishing their requirements is a straightforward breach.

## Anonymise properly or not at all

"A Tier-1 East African bank operating in seven markets" identifies roughly one institution to anyone in that market. If you are anonymising, anonymise: drop the market count, the tier, or both. If the detail is load-bearing, get permission to name instead.

State the choice in the paper. One line in the evidence base — *"The institution is not named in this paper by agreement"* — is the difference between discretion and vagueness. Readers assume an unnamed client is an invented one unless told otherwise.

**Public disclosure by the client changes the calculus.** If the client has presented the work at a conference or roundtable, that materially supports naming them. Cite the appearance. It is still not a substitute for written permission.

Mark the source documents confidential in the evidence base even when the findings are published. Offer redacted extracts and reference contacts under NDA — that converts a limitation into a sales step.

## Measured, target, estimate: three different things

Engagement documents mix them freely. A whitepaper must not.

- **Measured** — recorded during the work, ideally from instrumentation rather than self-report.
- **Target** — contractually agreed objectives. Useful for planning, not evidence of anything.
- **Estimate** — practitioner planning figures, such as "12 to 18 months for DevSecOps".

Label them visibly and define the labels where the reader meets them first. A proposal saying "≥50% reduction in findings, 100% of vendor code scanned, change failure rate below 5%" is almost always stating targets. Publishing those as achievements is the fastest way to lose a technical reader, because technical readers check.

## When the headline metric is missing

It will be. Source documents often hold the best numbers inside images the text extractor cannot read, or the measurement was scheduled and never completed.

The temptation is to reconstruct. Do not. Instead:

1. **Report the baseline you do have.** "Parts of the environment assessed at level 1 or 2 of five before implementation" is a real, citable fact.
2. **Say plainly that the end-state number was not collected**, and why. The client's own review saying metrics "were not yet available" is itself honest evidence of method.
3. **Give the published benchmark the reader should use instead**, with its caveats.
4. **Explain the mechanism.** "Deployment time falling from hours to minutes moves *lead time for changes* and makes higher *deployment frequency* possible" is a defensible causal claim without a fabricated figure.
5. **Hand the gap back.** "The post-production numbers are the bank's to publish" gives the client a reason to supply them for version two.

This reads as more rigorous than a complete set of soft numbers, and it is.

## Report the failures

Every engagement has three or four things that did not work. Put them in, with a heading that says so. In the paper built from this method, the "What did not work" page — a genuine learning curve on two practices, capacity limits on self-hosted build agents, and ongoing maintenance on an artefact mirror — was the single most credible page in the document.

The reasoning is simple. A reader who is evaluating vendors has read many papers in which nothing went wrong. Naming costs they will genuinely incur demonstrates that you have actually done the work, and it pre-empts the discovery conversation where those costs surface anyway.

Pair each failure with the correction made. That turns an admission into evidence of method.

## Refuse at least one claim

Find a figure your competitors quote that does not survive checking, and decline to use it in a visible box. In the DevSecOps paper this was the "defects cost 100× more to fix in production" claim, widely credited to NIST or IBM, which traces to neither.

This does three things: it demonstrates the standard of evidence applied everywhere else; it inoculates the reader against a competitor's deck; and it costs nothing, because the underlying point can be argued on mechanism instead.

## Sector-specific review

For banking, insurance and health, build in time for legal, compliance and product review **before** publication. Put a sign-off line in the colophon with space for a name and date. An unsigned line is a visible reminder; a missing one is a forgotten step.

UK CAP Code rule 3.7 requires documentary evidence to be held *before* a claim runs, not produced on request afterwards. Treat that as the schedule constraint it is, whatever your jurisdiction.

## Checklist

1. Every organisation named has given written permission, or is anonymised beyond identification.
2. No prospect, bid or live opportunity is named anywhere.
3. Every figure is labelled measured, target or estimate.
4. Missing metrics are disclosed, not reconstructed.
5. A "what did not work" section exists and is specific.
6. Source documents are described, marked confidential where they are, and offered under NDA.
7. The colophon carries an unsigned legal and compliance sign-off line.
