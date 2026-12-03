"""Add the owner-authorized live website checkout; preserve pinned Store/Free assets."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
EDITION = 'support-web-2026-12-03-v1'


def apply(out, commerce):
    text = commerce.section(
        ('Оплата на сайте', 'Website payments', 'Płatności na stronie', 'Оплата на сайті'),
        ('На сайте платёж обрабатывает Paddle — продавец по платёжной операции (Merchant of Record). Support 20 / 50 / 100 стоит 46 / 83 / 139 € в месяц без налогов. Итоговая сумма с применимыми налогами показывается до оплаты. Доступ открывается после серверной проверки покупки для одобренной фирмы.',
         'Website payments are processed by Paddle as Merchant of Record. Support 20 / 50 / 100 costs €46 / €83 / €139 per month before tax. The final total including applicable tax is shown before payment. Access opens after server verification of a purchase for an approved company.',
         'Płatności na stronie obsługuje Paddle jako Merchant of Record. Support 20 / 50 / 100 kosztuje 46 / 83 / 139 € miesięcznie bez podatków. Ostateczna kwota z należnymi podatkami jest pokazywana przed płatnością. Dostęp jest otwierany po serwerowej weryfikacji zakupu dla zatwierdzonej firmy.',
         'Платежі на сайті обробляє Paddle як Merchant of Record. Support 20 / 50 / 100 коштує 46 / 83 / 139 € на місяць без податків. Остаточна сума з відповідними податками показується до оплати. Доступ відкривається після серверної перевірки купівлі для схваленої компанії.'),
        ('Подписка продлевается автоматически ежемесячно до отмены. В кабинете откройте «Управлять подпиской», чтобы изменить способ оплаты или отменить продление. Оплаченный доступ сохраняется до конца периода, если платёж не возвращён. Для покупок на сайте действует полный возврат по запросу в течение 14 дней после платежа, включая продления. Напишите admin@jobhub.today, указав email покупки и номер транзакции.',
         'Subscriptions renew automatically every month until canceled. Open Manage subscription in your workspace to update payment details or cancel renewal. Paid access remains until the end of the period unless the payment is refunded. Website purchases, including renewals, receive a full refund on request within 14 days of payment. Email admin@jobhub.today with the purchase email and transaction reference.',
         'Subskrypcja odnawia się automatycznie co miesiąc do anulowania. W panelu otwórz Zarządzaj subskrypcją, aby zmienić metodę płatności lub wyłączyć odnawianie. Opłacony dostęp pozostaje do końca okresu, o ile płatność nie została zwrócona. Zakupy na stronie, również odnowienia, podlegają pełnemu zwrotowi na żądanie w ciągu 14 dni od płatności. Napisz na admin@jobhub.today, podając e-mail zakupu i numer transakcji.',
         'Підписка поновлюється автоматично щомісяця до скасування. У кабінеті відкрийте «Керувати підпискою», щоб змінити спосіб оплати або вимкнути поновлення. Оплачений доступ зберігається до кінця періоду, якщо платіж не повернуто. Для купівель на сайті, включно з поновленнями, діє повне повернення на запит протягом 14 днів після платежу. Напишіть admin@jobhub.today, зазначивши email купівлі та номер транзакції.'))
    for name in ('terms.html', 'support-subscription-terms.html', 'support-refunds.html'):
        p = out / name
        p.write_text(p.read_text(encoding='utf-8').replace('</main>', text + '</main>'), encoding='utf-8')
    p = out / 'support-pricing.html'
    current = p.read_text(encoding='utf-8')
    replacements = {
        'Оформите пакет в App Store или Google Play.': 'Оформите пакет на сайте через Paddle или в App Store / Google Play.',
        'Subscribe through the App Store or Google Play.': 'Subscribe on this website through Paddle or through the App Store / Google Play.',
        'Kup pakiet w App Store lub Google Play.': 'Kup pakiet na stronie przez Paddle lub w App Store / Google Play.',
        'Оформіть пакет в App Store або Google Play.': 'Оформіть пакет на сайті через Paddle або в App Store / Google Play.',
    }
    for before, after in replacements.items(): current = current.replace(before, after)
    p.write_text(current, encoding='utf-8')
    for name in ('paddle-checkout.html',):
        (out / name).write_bytes((ROOT / name).read_bytes())
    (out / 'assets/paddle-website-checkout.js').write_bytes((ROOT / 'assets/paddle-website-checkout.js').read_bytes())


def headers(out):
    p = out / '_headers'
    policy = "default-src 'self'; script-src 'self' https://cdn.paddle.com; style-src 'self' 'unsafe-inline'; frame-src https://*.paddle.com; connect-src 'self' https://jobapp-backend-f2u8.onrender.com https://*.paddle.com; img-src 'self' data: https://*.paddle.com; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'"
    with p.open('a', encoding='utf-8') as f:
        f.write('\n/paddle-checkout*\n  ! Content-Security-Policy\n  ! Referrer-Policy\n  Content-Security-Policy: ' + policy + '\n  Referrer-Policy: no-referrer\n  Cache-Control: no-store\n  X-Robots-Tag: noindex\n')
    p = out / 'support-site-manifest.json'
    data = json.loads(p.read_text()); data.update(live_payments=True, web_terms_version=EDITION)
    p.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
