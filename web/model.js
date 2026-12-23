// War-risk premium estimator. Pure functions; used by index.html and tested under Node.
// Every number comes from rates.json / routes.json (cited) or an input the user can see.
(function (root) {
  "use strict";
  const R_NM = 3440.065; // Earth radius in nautical miles

  function gcNm(a, b) { // great-circle distance between [lon,lat] points
    const r = Math.PI / 180, [l1, p1] = a, [l2, p2] = b;
    const h = Math.sin((p2 - p1) * r / 2) ** 2 + Math.cos(p1 * r) * Math.cos(p2 * r) * Math.sin((l2 - l1) * r / 2) ** 2;
    return 2 * R_NM * Math.asin(Math.min(1, Math.sqrt(h)));
  }

  function inRing(lon, lat, ring) {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i], [xj, yj] = ring[j];
      if ((yi > lat) !== (yj > lat) && lon < (xj - xi) * (lat - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }

  // Distance of each leg, and the part of it inside the listed area (sampled every ~5 nm).
  function measure(route, listedRing) {
    let total = 0, listed = 0, ibf = 0;
    const areas = new Set();
    for (const leg of route.legs) {
      for (let i = 1; i < leg.pts.length; i++) {
        const a = leg.pts[i - 1], b = leg.pts[i], d = gcNm(a, b);
        const n = Math.max(1, Math.ceil(d / 5));
        let inside = 0;
        for (let k = 0; k < n; k++) {
          const f = (k + 0.5) / n;
          if (listedRing && inRing(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, listedRing)) inside++;
        }
        total += d; listed += d * inside / n;
        if (leg.ibf) ibf += d;
      }
      if (leg.rate_area) areas.add(leg.rate_area);
    }
    return { totalNm: total, listedNm: listed, ibfNm: ibf, rateAreas: [...areas] };
  }

  // Most recent observation published on or before the voyage date.
  function rateFor(rates, area, date) {
    const obs = ((rates.areas[area] || {}).obs || []).filter(o => o.published <= date);
    return obs.length ? obs[obs.length - 1] : null;
  }

  function pick(o, point) {
    return point === "low" ? o.low : point === "high" ? o.high : (o.low + o.high) / 2;
  }

  /* inputs: {date:"YYYY-MM-DD", hullUsd, speedKn, vessel:"crude"|"clean"|"other",
              linkFactor (user multiplier, default 1), point:"low"|"mid"|"high",
              crewWagesPerDay (total basic wages per day, USD)} */
  function estimate(route, inputs, rates, listedRing) {
    const m = measure(route, listedRing);
    const hours = nm => nm / inputs.speedKn;
    const daysListed = hours(m.listedNm) / 24;
    const periods = daysListed > 0 ? Math.ceil(daysListed / 7) : 0;
    // The voyage pays one AP per 7-day period at the highest rate among the areas it touches (assumption).
    let best = null;
    for (const a of m.rateAreas) {
      const o = rateFor(rates, a, inputs.date);
      if (o && (!best || pick(o, inputs.point) > pick(best.obs, inputs.point))) best = { area: a, obs: o };
    }
    const typeF = inputs.vessel === "clean" ? rates.type_factor.clean_over_crude : 1;
    const linkF = inputs.linkFactor > 0 ? inputs.linkFactor : 1;
    const ratePct = best ? pick(best.obs, inputs.point) * typeF * linkF : 0;
    // No quote on or before the date: the premium is unknown (null), not zero.
    const ap = best || !periods ? periods * ratePct / 100 * inputs.hullUsd : null;
    const ibfDays = hours(m.ibfNm) / 24;
    const crew = ibfDays > 0 ? Math.max(5, Math.ceil(ibfDays)) * (inputs.crewWagesPerDay || 0) : 0;
    const ageDays = best ? Math.round((Date.parse(inputs.date) - Date.parse(best.obs.published)) / 864e5) : null;
    return {
      id: route.id, name: route.name, kind: route.kind,
      totalNm: m.totalNm, days: hours(m.totalNm) / 24, listedNm: m.listedNm, daysListed, periods,
      rateArea: best && best.area, obs: best && best.obs, obsAgeDays: ageDays,
      typeFactor: typeF, linkFactor: linkF, ratePct, apUsd: ap, ibfDays, crewBonusUsd: crew, totalUsd: ap === null ? null : ap + crew,
    };
  }

  const api = { gcNm, inRing, measure, rateFor, estimate };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.WarRiskModel = api;
})(typeof window !== "undefined" ? window : globalThis);
