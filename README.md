# OpenAEO

Free, open-source AEO: how to get your product recommended when buyers ask ChatGPT, Claude, Gemini, Perplexity, Copilot and Google AI what to use.

Two things live here:

1. **A skill** your coding agent runs: a full AEO audit of your product, done with free tools (a browser agent collects the answers, or you paste them by hand), ending in a ranked fix list.
2. **A knowledge base**: the method, case studies and playbooks behind it, written up by the original authors from audits they ran for founders. "We" and "our audits" in `knowledge/` refer to them.

No API keys, no paid tools, no dashboard. MIT licensed.

> Forked from [wespreadjam/openaeo](https://github.com/wespreadjam/openaeo) (MIT, © the original authors; see [LICENSE](LICENSE)). This fork removes the vendor promotion and hand-off integration and adds automated answer collection through a browser or computer-use agent.

## The skill

| Step                | What happens                                                                                                                                                                                                                                  |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Prompts             | Builds 20 to 30 questions your buyers ask AI, in their words and in your category's words, split by persona, budget, country, use case, "best X", "alternatives to", "X vs Y" and price. Branded questions stay out of the score.             |
| Answers             | Runs every question through Claude from a clean folder, and has a browser or computer-use agent ask ChatGPT, Gemini, Perplexity, Google AI Mode, AI Overviews and Copilot (one fresh chat per question, answers and cited URLs saved verbatim). A paste pack is the fallback. Three samples for the top questions, so you can see the noise. |
| Score               | Separates mentions, citations and actual recommendations. Records your position in each answer, share of voice against each competitor, competitors you weren't tracking, and questions where nobody gets recommended.                        |
| Accuracy            | Checks what AI says about your prices, plans and features against your live site, catches answers that confuse you with another company, and traces each wrong claim to the page it came from.                                                |
| Why competitors win | Compares the competitor pages AI cites with yours, checks what ranks on Google for the same questions, finds the lists, Reddit threads and YouTube videos that name competitors and not you, and lines up your profiles across the web.       |
| Site                | Checks robots.txt per host and key path for every AI crawler, whether your CDN blocks them anyway, pages that need JavaScript, prices as text, schema, canonicals, noindex tags, llms.txt and sitemaps.                                       |
| Devtools            | Tests whether a coding agent recommends your product, can install it from your docs alone, and what outdated code it writes from memory.                                                                                                      |
| Fixes               | A ranked fix list where every fix points to its evidence, then drafts: buyer-question pages, honest vs and alternatives pages, correction and outreach emails, profile text, docs updates. Edits your site's code on a branch if you say yes. |
| Measure             | Sets up AI referral tracking in GA4 or PostHog, a "how did you hear about us" option and signup attribution.                                                                                                                                  |
| Rerun               | Saves everything so you can rerun the same questions after shipping and see what moved.                                                                                                                                                       |

### Install (Claude Code)

```
/plugin marketplace add marcellosso/openaeo
/plugin install openaeo@openaeo
```

Then ask: "run an OpenAEO audit for example.com". Or type `/openaeo:openaeo`.

From your terminal instead:

```bash
claude plugin marketplace add marcellosso/openaeo
claude plugin install openaeo@openaeo
```

Other agents: clone this repo, point your agent at `skills/openaeo/SKILL.md` and ask it to follow it. The helper scripts need Python 3 and nothing else. Their tests: `python3 -I skills/openaeo/scripts/tests/test_scripts.py`. Collection is described in [`skills/openaeo/references/browser-collection.md`](skills/openaeo/references/browser-collection.md); `scripts/check_collection.py` checks a collected answers folder before scoring.

## The knowledge base

Everything in [`knowledge/`](knowledge/) works without the skill. Read it, copy it, use it for your clients.

| Folder                                                        | What's in it                                                                                                                                                                                                                                                                                                            |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`knowledge/method/`](knowledge/method/README.md)             | How to build the question set, collect and score answers, find the competitors AI actually picks, check your site, decide what to fix, keep content honest, track over time, measure traffic and avoid fooling yourself. Plus templates: a prompt worksheet, answer and scoring sheets, an action card and a rerun log. |
| [`knowledge/playbooks/`](knowledge/playbooks/README.md)       | Step-by-step how-tos: the 13 most common findings as a checklist, fixing wrong facts, buyer-question pages, comparison and alternatives pages, getting onto the lists AI cites, picking your first 20 pages, the devtool playbook, and writing an audit someone can act on.                                             |
| [`knowledge/case-studies/`](knowledge/case-studies/README.md) | What we found auditing real companies, what we recommended and what moved. Public customers are named; everyone else is anonymised and grouped by pattern.                                                                                                                                                              |

Start with the [common findings checklist](knowledge/playbooks/common-findings-checklist.md) if you only have an hour.

## What it doesn't do

The skill is one careful pass. It doesn't run hundreds of questions on a schedule, keep history and charts, or ship fixes on its own. Automated collection needs an agent that can drive a browser, and it stops and hands over to you at logins, captchas and 2FA rather than working around them; engines that block it fall back to the paste pack. It never fills in an answer it couldn't collect.

## Contributing

Issues and pull requests are welcome: fixes to the method, new checks, new playbooks, and corrections when an engine changes how it behaves. Please keep examples anonymised unless the company has agreed to be named.

## License

MIT. Original work © the wespreadjam/openaeo authors; see [LICENSE](LICENSE).
