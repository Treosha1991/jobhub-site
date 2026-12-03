(async () => {
  'use strict';
  const query = new URLSearchParams(location.search);
  const transaction = query.get('_ptxn');
  const lang = ['ru','en','pl','uk'].includes(query.get('lang')) ? query.get('lang') : 'en';
  // Paddle supports RU/EN/PL, but currently has no Ukrainian checkout locale.
  const checkoutLocale = lang === 'uk' ? 'en' : lang;
  document.documentElement.lang = lang;
  const labels = {
    ru: ['Перейти к оплате', 'Все тарифы', 'Итоговая сумма и налоги будут показаны перед оплатой.', 'Не удалось открыть оплату. Вернитесь к тарифам и повторите попытку.'],
    en: ['Continue to payment', 'All plans', 'The final total and tax are shown before payment.', 'Payment could not be opened. Return to the plans and try again.'],
    pl: ['Przejdź do płatności', 'Wszystkie pakiety', 'Ostateczna kwota i podatki zostaną pokazane przed płatnością.', 'Nie udało się otworzyć płatności. Wróć do pakietów i spróbuj ponownie.'],
    uk: ['Перейти до оплати', 'Усі тарифи', 'Остаточна сума й податки будуть показані до оплати.', 'Не вдалося відкрити оплату. Поверніться до тарифів і спробуйте ще раз.']
  }[lang];
  const status = document.getElementById('status'), button = document.getElementById('open-checkout');
  button.textContent = labels[0]; document.getElementById('back').textContent = labels[1];
  try {
    if (!/^txn_[a-z0-9]{26}$/.test(transaction || '')) throw new Error('transaction');
    const response = await fetch('https://jobapp-backend-f2u8.onrender.com/payments/paddle/live/config/', {credentials:'omit', cache:'no-store'});
    if (!response.ok) throw new Error('config');
    const {token} = await response.json();
    if (!token.startsWith('live_') || !window.Paddle) throw new Error('token');
    const returnUrl = 'https://jobapp-backend-f2u8.onrender.com/employer/billing/paddle/?transaction=' + encodeURIComponent(transaction) + '&lang=' + lang;
    Paddle.Initialize({token, checkout:{settings:{locale:checkoutLocale,showAddDiscounts:false}},
      eventCallback: event => {if (event.name === 'checkout.completed') location.assign(returnUrl);}});
    button.addEventListener('click', () => Paddle.Checkout.open({transactionId: transaction, settings:{locale:checkoutLocale, successUrl:returnUrl}}));
    status.textContent = labels[2]; button.hidden = false;
  } catch (_) { status.textContent = labels[3]; }
})();
