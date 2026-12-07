"""Optional full browser smoke test. Run ONLY against a fresh, disposable demo DB.

Requires the separately installed Playwright Python package and Chromium.
Start Django on 127.0.0.1:8000 and Vite on 127.0.0.1:3000 first.
Set CHROMIUM_EXECUTABLE if using a compatible preinstalled Chromium.
"""
import os

from playwright.sync_api import sync_playwright, expect

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,
        headless=True,
        args=['--no-sandbox', '--disable-dev-shm-usage', '--no-proxy-server', '--disable-gpu'],
    )
    page = browser.new_page(viewport={'width': 1366, 'height': 900})
    page.set_default_timeout(12000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def login(username):
        page.goto('http://127.0.0.1:3000/login')
        page.get_by_label('Username', exact=True).fill(username)
        page.get_by_label('Password', exact=True).fill('secret123')
        page.get_by_role('button', name='Log in', exact=True).click()
        page.wait_for_url('**/hospital' if username != 'Ananya' else '**/requests')
        expect(page.get_by_role('link', name=username, exact=True)).to_be_visible()

    def logout():
        page.get_by_title('Log out').click()
        page.wait_for_url('**/login')

    def inventory_row():
        page.get_by_role('link', name='My inventory').click()
        row = page.get_by_role('row').filter(has_text='B+').filter(has_text='Whole Blood')
        expect(row).to_be_visible()
        return row

    login('Arjun')
    page.get_by_role('link', name='Blood exchange', exact=True).click()
    page.get_by_role('link', name='Find blood stock').click()
    page.get_by_label('Blood group', exact=True).select_option('B+')
    page.get_by_label('Component', exact=True).select_option('Whole Blood')
    page.get_by_label('City', exact=True).fill('Hyderabad')
    supplier = page.locator('.stock-card').filter(has_text='Sunrise General Hospital')
    expect(supplier).to_be_visible()
    expect(supplier).to_contain_text('10 units')
    supplier.get_by_role('button', name='Request blood').click()
    page.get_by_label('Units needed').fill('3')
    page.get_by_label('Reason').fill('UI test replenishment')
    page.get_by_role('button', name='Send transfer request').click()
    page.wait_for_url('**/hospital/exchange/transfers?direction=outgoing')
    card = page.locator('.exchange-transfer').filter(has_text='UI test replenishment')
    expect(card).to_contain_text('pending', ignore_case=True)
    logout()

    login('Meera')
    page.get_by_role('link', name='Blood exchange', exact=True).click()
    page.get_by_role('link', name='Transfer requests').click()
    card = page.locator('.exchange-transfer').filter(has_text='UI test replenishment')
    card.get_by_role('button', name='Approve', exact=True).click()
    expect(card.get_by_text('approved', exact=True)).to_be_visible()
    row = inventory_row()
    expect(row.get_by_role('cell').nth(2)).to_have_text('10')
    expect(row.get_by_role('cell').nth(3)).to_have_text('3')
    expect(row.get_by_role('cell').nth(4)).to_have_text('7')
    page.get_by_role('link', name='Transfer requests').click()
    card.get_by_role('button', name='Mark dispatched').click()
    expect(card.get_by_text('dispatched', exact=True)).to_be_visible()
    row = inventory_row()
    expect(row.get_by_role('cell').nth(2)).to_have_text('7')
    expect(row.get_by_role('cell').nth(3)).to_have_text('0')
    logout()

    login('Arjun')
    page.get_by_role('link', name='Blood exchange', exact=True).click()
    page.get_by_role('link', name='Transfer requests').click()
    card = page.locator('.exchange-transfer').filter(has_text='UI test replenishment')
    card.get_by_role('button', name='Confirm receipt').click()
    expect(card.get_by_text('completed', exact=True)).to_be_visible()
    page.get_by_label('Status', exact=True).select_option('completed')
    expect(card).to_be_visible()
    row = inventory_row()
    expect(row.get_by_role('cell').nth(2)).to_have_text('5')
    logout()

    login('Ananya')
    expect(page.get_by_role('link', name='Blood exchange', exact=True)).to_have_count(0)
    page.goto('http://127.0.0.1:3000/requests/7')
    expect(page.get_by_role('button', name='I can give')).to_be_visible()
    expect(page.get_by_role('link', name='View request', exact=True)).to_have_count(0)
    assert not errors, errors
    print('End-to-end browser test passed: login, search, request, approve, reserve, dispatch, receive, history, inventory totals, donor access, and duplicate link.')
    browser.close()
