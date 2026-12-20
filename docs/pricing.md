# How war risk is priced for a Gulf transit

Research notes for the premium estimator (slice 5). Every figure below is quoted from a dated public source; the machine-readable list is `data/pricing/ap_observations.csv`. Educational only: none of this is a quote or insurance advice. Sources were read 2026-12-19/20.

**Quote status.** Some pages could only be read in part. Rows marked `summary` in the CSV come from an automated summary of the unread part of the article, not from text we saw verbatim, so check them against the article before relying on them. Rows marked `verbatim` were read in the article's own words.

## The covers a transiting ship needs

| Cover | Who buys it | How it is priced | Source |
|---|---|---|---|
| **Hull & machinery war** (Institute War and Strikes Clauses, hulls) | Shipowner | Two tiers: an annual premium for worldwide trading outside listed areas, plus an **additional premium (AP / AWRP)** each time the ship enters a JWC listed area. The AP is a percentage of the insured hull value and "usually cover[s] a seven-day period". | [London P&I, War risks intro](https://www.londonpandi.com/documents/war-risks-intro-english); [Lloyd's Register Horizons, July 2026](https://www.lr.org/en/knowledge/horizons/july-2026/war-risk-insurance-under-pressure-as-volatility-reshapes-shipping-routes/); [Argus explainer, 3 Mar 2026](https://www.argusmedia.com/en/news-and-insights/latest-market-news/2795769-explainer-war-risk-insurance-and-awrp): "Without this extra premium, vessels are not insured to pass through these waters." |
| **P&I war** | Shipowner (and charterers for their own liabilities) | Mutual P&I excludes war; clubs write war P&I on an excess basis "of either $500m of a vessel's underlying policy or hull value, whichever is greater". London P&I's war P&I limit is "currently US$500m". On 3 Mar 2026 all 12 International Group clubs gave 72 hours' notice of cancellation of parts of their war cover in the Gulf (charterers' war cover), offering to reinstate "at terms to be agreed". | [Howden, 31 Mar 2026](https://www.howdengroup.com/ph-en/insights/strait-of-hormuz-marine-war-market-offering-cover-for-vessels-in-high-risk-areas); [London P&I](https://www.londonpandi.com/documents/war-risks-intro-english); [S&P Global, 3 Mar 2026](https://www.spglobal.com/market-intelligence/en/news-insights/articles/2026/3/marine-war-insurance-for-hormuz-dries-up-as-middle-east-war-intensifies-99283143) |
| **Cargo war** (Institute War Clauses, cargo 2009) | Cargo owner | Charged per voyage; open-cover placements "often adjustable". Cover ends shortly after discharge; it excludes frustration of the voyage, so rerouting costs may not be recoverable. | [Howden](https://www.howdengroup.com/ph-en/insights/strait-of-hormuz-marine-war-market-offering-cover-for-vessels-in-high-risk-areas); [LR Horizons](https://www.lr.org/en/knowledge/horizons/july-2026/war-risk-insurance-under-pressure-as-volatility-reshapes-shipping-routes/) |
| **Crew war bonus** | Shipowner (crew cost, not insurance) | IBF warlike operations area for the Persian Gulf, Hormuz and designated Gulf of Oman waters: a bonus "equivalent to their basic wage, payable for at least five days" and per extra day; death and disability compensation doubled; right to refuse and be repatriated at company cost with two months' basic wages. The Philippines extended the designation for its seafarers to 23 Jan 2027. Applies to IBF-agreement ships (about 15,000) and, by Philippine order, to all ships with Filipino crew. | [Splash247, 16 Dec 2026](https://splash247.com/filipino-seafarers-retain-hormuz-refusal-rights-into-2027/); [Al Arabiya/AFP, 1 Jul 2026](https://english.alarabiya.net/News/gulf/2026/07/01/shipping-employers-and-unions-still-consider-hormuz-a-war-zone) |
| **Blocking & trapping; detention** | Shipowner | Hull war addendum: a total-loss claim after a defined period of trapping; prolonged detainment can become a constructive total loss after 12 months. | [LR Horizons](https://www.lr.org/en/knowledge/horizons/july-2026/war-risk-insurance-under-pressure-as-volatility-reshapes-shipping-routes/) |
| **War loss of hire, kidnap & ransom** | Shipowner | Not priced in any source we read. Left out of the estimator unless a dated source is found (logged as a gap). | none yet |

**Who pays the AP.** Most English-law charters carry BIMCO CONWARTIME (time charters) or VOYWAR (voyage charters), which let owners refuse orders into war-risk areas ([Howden](https://www.howdengroup.com/ph-en/insights/strait-of-hormuz-marine-war-market-offering-cover-for-vessels-in-high-risk-areas)). How the AP is passed to charterers under those clauses was not stated in the sources read; the estimator treats it as a voyage cost without assigning it.

**Notices of cancellation.** Underwriters can "simultaneously cancel and reinstate war risk cover on revised terms"; "Typical notice periods are seven days (common for shipping) or 72/48 hours in some cases" ([Howden](https://www.howdengroup.com/ph-en/insights/strait-of-hormuz-marine-war-market-offering-cover-for-vessels-in-high-risk-areas)). Listed-area changes take effect on seven days' notice ([London P&I](https://www.londonpandi.com/documents/war-risks-intro-english)). In January 2024 Red Sea quotes shortened from seven-day cover to "24 hours being the norm" ([Reuters via Insurance Journal, 16 Jan 2024](https://www.insurancejournal.com/news/international/2024/01/16/755775.htm)).

**What moves the price for one ship.** The sources say rates differ by exposure: "higher rates applied to vessels considered to be more exposed", and vessels "linked, directly or indirectly, to certain countries face heightened exposure" ([LR Horizons](https://www.lr.org/en/knowledge/horizons/july-2026/war-risk-insurance-under-pressure-as-volatility-reshapes-shipping-routes/)); the price depends on the ship's size, flag, ownership and cargo (paraphrase of [S&P Global, 3 Mar 2026](https://www.spglobal.com/market-intelligence/en/news-insights/articles/2026/3/marine-war-insurance-for-hormuz-dries-up-as-middle-east-war-intensifies-99283143)); clean tankers paid more than crude tankers in June 2026 (BRS, row H02 vs H03). None of the sources gives numeric multipliers for these factors, so any multiplier in the estimator is an **assumption** and will be labelled as one.

## Additional premium observations, Strait of Hormuz / Gulf

% of hull (H&M) value per transit or 7-day period. IDs refer to the CSV.

| Observed | Rate | Context | Source |
|---|---|---|---|
| ~2024-2025 (stable ~18 months) | 0.05%-0.07% for 7 days in the Gulf | quiet baseline | S&P Platts, 13 Jun 2025 (G01, summary) |
| 19 Jun 2025 | 0.2% (from 0.125%) | Israel-Iran strikes from 13 Jun 2025 | Marsh via S&P Platts (G02, summary) |
| 23 Jun 2025 | 0.5% (from ~0.2-0.3% a week before) | US strikes on Iran; Iranian missiles at US base in Qatar | Reuters (G03) |
| Feb 2026 | ~0.25% (S&P) / 0.15-0.2% (Argus) | before the strikes of 28 Feb 2026 | G04, G05 |
| early Mar 2026 | up to 1% for 7 days, Gulf calls **not** via Hormuz; Hormuz transit cover "almost impossible to buy" | war from 28 Feb; JWC adds Bahrain, Djibouti, Kuwait, Oman, Qatar (JWLA-033, 3 Mar) | McGill & Partners via S&P (G06) |
| early Jun 2026 | ~10% (BRS); clean 7-9%, crude 5-5.75% | | BRS via S&P Platts (H01-H03) |
| Jun 2026 | 4.5-6% average before the deal; 3-4% after | preliminary US-Iran agreement 18 Jun | Marsh via S&P Platts (H04, H05, summary) |
| Jul 2026 | 1-3% "weeks" before; 7.5-10% on 22 Jul | eight ships hit 13-20 Jul (IMO) | Marsh via S&P / Al Jazeera (H06 summary, H07) |
| Dec 2026 | ~5% "in recent weeks"; ~7% on 18 Dec | Iran widening attacks on vessels | McGill & Partners via Bloomberg (H08, H09) |

Sources disagree at the same date (e.g. early June 2026: BRS ~10% vs Marsh average 4.5-6%), because they quote different ship types, averages vs individual quotes, and different brokers. The estimator should carry a **range**, not a point.

## For comparison: Red Sea / Bab el-Mandeb

| Observed | Rate | Source |
|---|---|---|
| Jan 2024 | 0.7% → ~1% in a week | Reuters (R01, R02) |
| Jul 2025 | at least 0.7% (from 0.3%) after attacks of 6-7 Jul | S&P Platts (R03, summary) |
| 22 Jul 2026 | Bab el-Mandeb 0.5% (from 0.3%); Red Sea off western Saudi Arabia 0.1% | Marsh via S&P / Al Jazeera (R04, R05) |

## Gaps (to fill before the estimator relies on them)

- No dated observation between 23 Jul and 18 Dec 2026.
- Lloyd's List's "Gulf war risk premiums topping double-digit millions of dollars per trip" could not be read (paywall).
- No numeric factor for flag, ownership links, crew nationality, vessel age or type beyond the June 2026 clean/crude split.
- No published prices for P&I war, war loss of hire, K&R or cargo war in the area.
- No 2026 figure for a per-transit dollar cost from a broker (Bloomberg's "$7 million for a $100 million tanker" is its own arithmetic on the 7% quote).
