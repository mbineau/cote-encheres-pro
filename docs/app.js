(function () {
  'use strict';

  // Checkout Links Polar.sh en production (organisation MBI)
  const CHECKOUT_CONFIG = {
    monthly: 'https://buy.polar.sh/polar_cl_8j8R3nQUZl7iDtEwSiD3VRX8RGNcXHIQEbteE1lD8aP',
    annual: 'https://buy.polar.sh/polar_cl_est1pLpWRMGpPlNbdIAIQfxWvycs5RTinUSc64e8Ykt',
    lifetime: 'https://buy.polar.sh/polar_cl_RERhGJwoPXuvmpwK55cAxZ6SXgrHh9oRYCfch36J5R2',
    contactEmail: ''
  };

  const carsInput = document.getElementById('roi-cars');
  const gainInput = document.getElementById('roi-gain');
  const carsVal = document.getElementById('roi-cars-val');
  const gainVal = document.getElementById('roi-gain-val');
  const roiTotal = document.getElementById('roi-total');
  const roiMult = document.getElementById('roi-mult');

  function updateRoi() {
    if (!carsInput || !gainInput) return;
    const cars = parseInt(carsInput.value, 10) || 1;
    const gain = parseInt(gainInput.value, 10) || 450;
    const monthly = cars * gain;
    const mult = Math.max(1, Math.round(monthly / 29));
    carsVal.textContent = String(cars);
    gainVal.textContent = `${gain.toLocaleString('fr-FR')} €`;
    roiTotal.textContent = `${monthly.toLocaleString('fr-FR')} € / mois`;
    roiMult.textContent = `Soit ${mult}x le coût de l'abonnement Pro (29 €/mois)`;
  }

  if (carsInput && gainInput) {
    carsInput.addEventListener('input', updateRoi);
    gainInput.addEventListener('input', updateRoi);
    updateRoi();
  }

  const modal = document.getElementById('checkout-modal');
  const modalTitle = document.getElementById('modal-title');
  const modalDesc = document.getElementById('modal-desc');
  const modalActions = document.getElementById('modal-actions');
  const modalClose = document.getElementById('modal-close');

  if (modalClose && modal) {
    modalClose.addEventListener('click', () => modal.classList.add('hidden'));
    modal.addEventListener('click', (e) => {
      if (e.target === modal) modal.classList.add('hidden');
    });
  }

  const PLAN_LABELS = {
    monthly: 'Pro Mensuel — 29 €/mois',
    annual: 'Pro Annuel — 249 €/an',
    lifetime: 'Pass Fondateur — 79 € à vie'
  };

  document.querySelectorAll('[data-checkout]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const plan = btn.getAttribute('data-checkout');
      const url = CHECKOUT_CONFIG[plan];
      if (url && /^https?:\/\//i.test(url)) {
        window.open(url, '_blank', 'noopener,noreferrer');
        return;
      }
      if (!modal) return;
      modalTitle.textContent = PLAN_LABELS[plan] || 'Enchères Auto Pro';
      modalDesc.textContent =
        "La billetterie en ligne est en cours de raccordement final. En attendant, vous pouvez installer la version Gratuite (5 estimations/jour) et activer votre clé Pro dès réception.";
      modalActions.innerHTML = '';
      const closeBtn = document.createElement('button');
      closeBtn.type = 'button';
      closeBtn.className = 'btn btn-primary btn-sm';
      closeBtn.textContent = 'Compris';
      closeBtn.addEventListener('click', () => modal.classList.add('hidden'));
      modalActions.appendChild(closeBtn);
      modal.classList.remove('hidden');
    });
  });
})();
