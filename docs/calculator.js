(function (root) {
  'use strict';

  const ALCOPA = {
    ADJUDICATION_RATE_TTC: 0.144,
    ADJUDICATION_MIN_TTC: 360,
    DOSSIER_CIRANO_TTC: 225,
    DOSSIER_STANDARD_TTC: 140,
    LIVE_FEES: {
      salle: 0,
      alcopa_live: 45,
      interencheres: 80
    }
  };

  const INTERENCHERES = {
    JUDICIAIRE_RATE_PCT: 14.28,
    VOLONTAIRE_DEFAULT_PCT: 16.8,
    LIVE_FEE_TTC: 72
  };

  function toNum(v, fallback) {
    const n = Number(v);
    return Number.isFinite(n) ? n : fallback;
  }

  function calculateAlcopaCost(bidPrice, feeMode, includeCirano, liveChannel, repairBudget) {
    const repairs = Math.max(0, Math.round(toNum(repairBudget, 0)));
    const mode = feeMode === 'inclus' ? 'inclus' : 'en_sus';
    if (!Number.isFinite(bidPrice) || bidPrice <= 0) {
      return {
        bidPrice: 0,
        feeMode: mode,
        adjudicationFee: 0,
        dossierFee: 0,
        liveFee: 0,
        totalFees: 0,
        repairBudget: repairs,
        totalCost: repairs
      };
    }

    const bid = Math.round(bidPrice);
    if (mode === 'inclus') {
      return {
        bidPrice: bid,
        feeMode: 'inclus',
        adjudicationFee: 0,
        dossierFee: 0,
        liveFee: 0,
        totalFees: 0,
        repairBudget: repairs,
        totalCost: bid + repairs
      };
    }

    const adjudicationFee = Math.max(
      ALCOPA.ADJUDICATION_MIN_TTC,
      Math.round(bid * ALCOPA.ADJUDICATION_RATE_TTC)
    );
    const dossierFee = includeCirano ? ALCOPA.DOSSIER_CIRANO_TTC : ALCOPA.DOSSIER_STANDARD_TTC;
    const liveFee = ALCOPA.LIVE_FEES[liveChannel] !== undefined ? ALCOPA.LIVE_FEES[liveChannel] : ALCOPA.LIVE_FEES.alcopa_live;
    const totalFees = adjudicationFee + dossierFee + liveFee;

    return {
      bidPrice: bid,
      feeMode: 'en_sus',
      adjudicationFee,
      dossierFee,
      liveFee,
      totalFees,
      repairBudget: repairs,
      totalCost: bid + totalFees + repairs
    };
  }

  function calculateAlcopaMaxBid(marketValue, targetMarginPct, feeMode, includeCirano, liveChannel, repairBudget, bidStep) {
    const step = Math.max(10, Math.round(toNum(bidStep, 100)));
    const repairs = Math.max(0, Math.round(toNum(repairBudget, 0)));
    const marginPct = Math.max(0, Math.min(80, toNum(targetMarginPct, 20)));
    const market = Math.max(0, Math.round(toNum(marketValue, 0)));

    if (market <= 0) {
      return { maxBid: 0, targetTotal: 0, projectedFees: 0, projectedTotal: repairs, effectiveMarginPct: 0 };
    }

    const targetTotal = Math.max(0, Math.round(market * (1 - marginPct / 100)));
    const mode = feeMode === 'inclus' ? 'inclus' : 'en_sus';
    let rawBid = 0;

    if (mode === 'inclus') {
      rawBid = Math.max(0, targetTotal - repairs);
    } else {
      const dossierFee = includeCirano ? ALCOPA.DOSSIER_CIRANO_TTC : ALCOPA.DOSSIER_STANDARD_TTC;
      const liveFee = ALCOPA.LIVE_FEES[liveChannel] !== undefined ? ALCOPA.LIVE_FEES[liveChannel] : ALCOPA.LIVE_FEES.alcopa_live;
      const available = targetTotal - repairs - dossierFee - liveFee;
      if (available <= 0) {
        rawBid = 0;
      } else {
        const proportional = available / (1 + ALCOPA.ADJUDICATION_RATE_TTC);
        rawBid = proportional >= 2500 ? proportional : Math.max(0, available - ALCOPA.ADJUDICATION_MIN_TTC);
      }
    }

    let maxBid = Math.max(0, Math.floor(rawBid / step) * step);
    let cost = calculateAlcopaCost(maxBid, mode, includeCirano, liveChannel, repairs);
    while (maxBid >= step && cost.totalCost > targetTotal) {
      maxBid -= step;
      cost = calculateAlcopaCost(maxBid, mode, includeCirano, liveChannel, repairs);
    }

    const projectedTotal = maxBid > 0 ? cost.totalCost : repairs;
    const projectedFees = maxBid > 0 ? cost.totalFees : 0;
    const effectiveMarginPct = Math.round(((market - projectedTotal) / market) * 1000) / 10;

    return { maxBid, targetTotal, projectedFees, projectedTotal, effectiveMarginPct };
  }

  function calculateInterencheresCost(bidPrice, feeMode, volontaireRatePct, includeLiveFee, dossierFee, repairBudget) {
    const repairs = Math.max(0, Math.round(toNum(repairBudget, 0)));
    const mode = feeMode === 'inclus' ? 'inclus' : (feeMode === 'judiciaire' ? 'judiciaire' : 'volontaire');
    const ratePct = mode === 'inclus'
      ? 0
      : (mode === 'judiciaire'
          ? INTERENCHERES.JUDICIAIRE_RATE_PCT
          : Math.max(0, Math.min(35, toNum(volontaireRatePct, INTERENCHERES.VOLONTAIRE_DEFAULT_PCT))));

    if (!Number.isFinite(bidPrice) || bidPrice <= 0) {
      return {
        bidPrice: 0,
        feeMode: mode,
        ratePct,
        adjudicationFee: 0,
        dossierFee: 0,
        liveFee: 0,
        totalFees: 0,
        repairBudget: repairs,
        totalCost: repairs
      };
    }

    const bid = Math.round(bidPrice);
    if (mode === 'inclus') {
      return {
        bidPrice: bid,
        feeMode: 'inclus',
        ratePct: 0,
        adjudicationFee: 0,
        dossierFee: 0,
        liveFee: 0,
        totalFees: 0,
        repairBudget: repairs,
        totalCost: bid + repairs
      };
    }

    const adjudicationFee = Math.round(bid * (ratePct / 100));
    const dossier = Math.max(0, Math.round(toNum(dossierFee, 0)));
    const liveFee = includeLiveFee ? INTERENCHERES.LIVE_FEE_TTC : 0;
    const totalFees = adjudicationFee + dossier + liveFee;

    return {
      bidPrice: bid,
      feeMode: mode,
      ratePct,
      adjudicationFee,
      dossierFee: dossier,
      liveFee,
      totalFees,
      repairBudget: repairs,
      totalCost: bid + totalFees + repairs
    };
  }

  function calculateInterencheresMaxBid(marketValue, targetMarginPct, feeMode, volontaireRatePct, includeLiveFee, dossierFee, repairBudget, bidStep) {
    const step = Math.max(10, Math.round(toNum(bidStep, 100)));
    const repairs = Math.max(0, Math.round(toNum(repairBudget, 0)));
    const marginPct = Math.max(0, Math.min(80, toNum(targetMarginPct, 20)));
    const market = Math.max(0, Math.round(toNum(marketValue, 0)));
    const mode = feeMode === 'inclus' ? 'inclus' : (feeMode === 'judiciaire' ? 'judiciaire' : 'volontaire');

    if (market <= 0) {
      return { maxBid: 0, targetTotal: 0, projectedFees: 0, projectedTotal: repairs, effectiveMarginPct: 0 };
    }

    const targetTotal = Math.max(0, Math.round(market * (1 - marginPct / 100)));
    let rawBid = 0;
    if (mode === 'inclus') {
      rawBid = Math.max(0, targetTotal - repairs);
    } else {
      const ratePct = mode === 'judiciaire'
        ? INTERENCHERES.JUDICIAIRE_RATE_PCT
        : Math.max(0, Math.min(35, toNum(volontaireRatePct, INTERENCHERES.VOLONTAIRE_DEFAULT_PCT)));
      const dossier = Math.max(0, Math.round(toNum(dossierFee, 0)));
      const liveFee = includeLiveFee ? INTERENCHERES.LIVE_FEE_TTC : 0;
      const available = targetTotal - repairs - dossier - liveFee;
      rawBid = available > 0 ? available / (1 + ratePct / 100) : 0;
    }

    let maxBid = Math.max(0, Math.floor(rawBid / step) * step);
    let cost = calculateInterencheresCost(maxBid, mode, volontaireRatePct, includeLiveFee, dossierFee, repairs);
    while (maxBid >= step && cost.totalCost > targetTotal) {
      maxBid -= step;
      cost = calculateInterencheresCost(maxBid, mode, volontaireRatePct, includeLiveFee, dossierFee, repairs);
    }

    const projectedTotal = maxBid > 0 ? cost.totalCost : repairs;
    const projectedFees = maxBid > 0 ? cost.totalFees : 0;
    const effectiveMarginPct = Math.round(((market - projectedTotal) / market) * 1000) / 10;

    return { maxBid, targetTotal, projectedFees, projectedTotal, effectiveMarginPct };
  }

  function formatEur(n) {
    if (!Number.isFinite(n)) return '—';
    return `${Math.round(n).toLocaleString('fr-FR')} €`;
  }

  function bindAlcopaDom(container) {
    const bidEl = container.querySelector('#alc-bid');
    const feeModeEl = container.querySelector('#alc-fee-mode');
    const ciranoEl = container.querySelector('#alc-cirano');
    const liveEl = container.querySelector('#alc-live');
    const marketEl = container.querySelector('#alc-market');
    const marginEl = container.querySelector('#alc-margin');
    const repairEl = container.querySelector('#alc-repair');

    const totalOut = container.querySelector('#out-total');
    const maxBidOut = container.querySelector('#out-max-bid');
    const adjOut = container.querySelector('#out-adj');
    const dossierOut = container.querySelector('#out-dossier');
    const liveOut = container.querySelector('#out-live');
    const feesOut = container.querySelector('#out-fees');
    const repairOut = container.querySelector('#out-repair');
    const verdictOut = container.querySelector('#out-verdict');

    function update() {
      const bid = toNum(bidEl.value, 0);
      const feeMode = feeModeEl.value;
      const includeCirano = Boolean(ciranoEl.checked);
      const liveChannel = liveEl.value;
      const market = toNum(marketEl.value, 0);
      const margin = toNum(marginEl.value, 20);
      const repair = toNum(repairEl.value, 0);

      ciranoEl.disabled = feeMode === 'inclus';
      liveEl.disabled = feeMode === 'inclus';

      const res = calculateAlcopaCost(bid, feeMode, includeCirano, liveChannel, repair);
      const maxRes = calculateAlcopaMaxBid(market, margin, feeMode, includeCirano, liveChannel, repair, 100);

      totalOut.textContent = formatEur(res.totalCost);
      maxBidOut.textContent = maxRes.maxBid > 0 ? formatEur(maxRes.maxBid) : '0 €';
      adjOut.textContent = formatEur(res.adjudicationFee);
      dossierOut.textContent = formatEur(res.dossierFee);
      liveOut.textContent = formatEur(res.liveFee);
      feesOut.textContent = formatEur(res.totalFees);
      repairOut.textContent = formatEur(res.repairBudget);

      if (market > 0 && res.totalCost > 0) {
        const diff = market - res.totalCost;
        const pct = Math.round((diff / market) * 100);
        if (diff >= market * (margin / 100)) {
          verdictOut.className = 'calc-verdict good';
          verdictOut.textContent = `Sous votre plafond (-${pct} % sous cote) : marge brute estimée +${formatEur(diff)}.`;
        } else if (diff > 0) {
          verdictOut.className = 'calc-verdict warn';
          verdictOut.textContent = `Marge serrée (+${formatEur(diff)}, soit ${pct} % sous cote) — visez ${formatEur(maxRes.maxBid)} max au marteau.`;
        } else {
          verdictOut.className = 'calc-verdict bad';
          verdictOut.textContent = `Au-dessus de la cote marché (+${formatEur(Math.abs(diff))} de dépassement) — ne dépassez pas ${formatEur(maxRes.maxBid)}.`;
        }
      } else {
        verdictOut.className = 'calc-verdict';
        verdictOut.textContent = 'Saisissez une cote marché pour calculer votre enchère marteau maximale.';
      }
    }

    container.querySelectorAll('input, select').forEach((el) => {
      el.addEventListener('input', update);
      el.addEventListener('change', update);
    });
    update();
  }

  function bindInterencheresDom(container) {
    const bidEl = container.querySelector('#ie-bid');
    const feeModeEl = container.querySelector('#ie-fee-mode');
    const volRateEl = container.querySelector('#ie-vol-rate');
    const liveEl = container.querySelector('#ie-live');
    const dossierEl = container.querySelector('#ie-dossier');
    const marketEl = container.querySelector('#ie-market');
    const marginEl = container.querySelector('#ie-margin');
    const repairEl = container.querySelector('#ie-repair');

    const totalOut = container.querySelector('#out-total');
    const maxBidOut = container.querySelector('#out-max-bid');
    const rateOut = container.querySelector('#out-rate');
    const adjOut = container.querySelector('#out-adj');
    const dossierOut = container.querySelector('#out-dossier');
    const liveOut = container.querySelector('#out-live');
    const feesOut = container.querySelector('#out-fees');
    const repairOut = container.querySelector('#out-repair');
    const verdictOut = container.querySelector('#out-verdict');

    function update() {
      const bid = toNum(bidEl.value, 0);
      const feeMode = feeModeEl.value;
      const volRate = toNum(volRateEl.value, 16.8);
      const includeLive = Boolean(liveEl.checked);
      const dossier = toNum(dossierEl.value, 0);
      const market = toNum(marketEl.value, 0);
      const margin = toNum(marginEl.value, 20);
      const repair = toNum(repairEl.value, 0);

      volRateEl.disabled = feeMode !== 'volontaire';
      liveEl.disabled = feeMode === 'inclus';
      dossierEl.disabled = feeMode === 'inclus';

      const res = calculateInterencheresCost(bid, feeMode, volRate, includeLive, dossier, repair);
      const maxRes = calculateInterencheresMaxBid(market, margin, feeMode, volRate, includeLive, dossier, repair, 100);

      totalOut.textContent = formatEur(res.totalCost);
      maxBidOut.textContent = maxRes.maxBid > 0 ? formatEur(maxRes.maxBid) : '0 €';
      rateOut.textContent = `${res.ratePct.toFixed(2).replace('.', ',')} %`;
      adjOut.textContent = formatEur(res.adjudicationFee);
      dossierOut.textContent = formatEur(res.dossierFee);
      liveOut.textContent = formatEur(res.liveFee);
      feesOut.textContent = formatEur(res.totalFees);
      repairOut.textContent = formatEur(res.repairBudget);

      if (market > 0 && res.totalCost > 0) {
        const diff = market - res.totalCost;
        const pct = Math.round((diff / market) * 100);
        if (diff >= market * (margin / 100)) {
          verdictOut.className = 'calc-verdict good';
          verdictOut.textContent = `Sous votre plafond (-${pct} % sous cote) : marge brute estimée +${formatEur(diff)}.`;
        } else if (diff > 0) {
          verdictOut.className = 'calc-verdict warn';
          verdictOut.textContent = `Marge serrée (+${formatEur(diff)}, soit ${pct} % sous cote) — visez ${formatEur(maxRes.maxBid)} max au marteau.`;
        } else {
          verdictOut.className = 'calc-verdict bad';
          verdictOut.textContent = `Au-dessus de la cote marché (+${formatEur(Math.abs(diff))} de dépassement) — ne dépassez pas ${formatEur(maxRes.maxBid)}.`;
        }
      } else {
        verdictOut.className = 'calc-verdict';
        verdictOut.textContent = 'Saisissez une cote marché pour calculer votre enchère marteau maximale.';
      }
    }

    container.querySelectorAll('input, select').forEach((el) => {
      el.addEventListener('input', update);
      el.addEventListener('change', update);
    });
    update();
  }

  if (typeof document !== 'undefined') {
    document.querySelectorAll('[data-calc="alcopa"]').forEach(bindAlcopaDom);
    document.querySelectorAll('[data-calc="interencheres"]').forEach(bindInterencheresDom);
  }

  const api = {
    ALCOPA,
    INTERENCHERES,
    calculateAlcopaCost,
    calculateAlcopaMaxBid,
    calculateInterencheresCost,
    calculateInterencheresMaxBid
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.EncheresCalculator = api;
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
