'use strict';
function budgetTotal(quantity, rate) {
  if (!Number.isInteger(quantity) || quantity < 1 || quantity > 1000000 || !Number.isFinite(rate) || rate <= 0 || rate > 1000000000) return null;
  const cents = Math.round(rate * 100);
  if (!Number.isSafeInteger(cents * quantity)) return null;
  return cents * quantity / 100;
}
if (typeof module !== 'undefined') module.exports = { budgetTotal };
if (typeof document !== 'undefined') {
  const form = document.getElementById('budget');
  const out = document.getElementById('result');
  form.addEventListener('input', () => { out.textContent = 'Введите данные и нажмите «Рассчитать».'; });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const value = budgetTotal(Number(document.getElementById('qty').value), Number(document.getElementById('rate').value));
    out.textContent = value === null ? 'Проверьте количество и ставку: расчёт недоступен.' : new Intl.NumberFormat('ru-KZ', {style:'currency', currency:'KZT', maximumFractionDigits:2}).format(value);
  });
}
