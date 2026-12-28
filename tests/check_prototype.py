    """Smoke tests of local HTML demo only; requires playwright and Chromium."""
    from pathlib import Path
    from playwright.sync_api import sync_playwright
    path=Path(__file__).resolve().parents[1]/'prototype/index.html'
    with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000}); errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(path.read_text(encoding='utf-8'))
    assert page.get_by_role('heading',name='Dashboard de madurez').is_visible()
    assert page.get_by_text('2.50 / 5',exact=True).is_visible()
    print('PASS dashboard fixture')
    page.get_by_role('button',name='Cuestionario',exact=True).click();page.locator('#search').fill('ID.AM-02')
    assert page.locator('#unit-table tbody tr').count()==1
    page.get_by_role('button',name='Abrir ID.AM-02').click()
    page.locator('input[name=score][value="0"]').check();page.locator('#note').fill('')
    page.get_by_role('button',name='Guardar en demo').click();assert 'justifica' in page.locator('#form-error').inner_text()
    page.locator('#note').fill('Ejemplo sintético de ausencia confirmada.');page.get_by_role('button',name='Guardar en demo').click();assert 'Guardado en memoria' in page.locator('#live').inner_text()
    print('PASS filtering and local score form validation/save')
    page.get_by_role('button',name='Cuestionario',exact=True).click();page.locator('#search').fill('ID.AM-02');assert page.locator('#unit-table tbody tr td').nth(3).inner_text()=='0'
    print('PASS zero displayed, not N/D')
    page.get_by_role('button',name='Recomendaciones',exact=True).click();page.locator('#priority').select_option('Alta');assert page.locator('#rec-list tbody tr').count()==1
    print('PASS recommendation filter')
    page.get_by_role('button',name='Revisión y cierre',exact=True).click();assert page.get_by_role('button',name='Finalizar evaluación').is_disabled()
    print('PASS closure blocker')
    for n in ['Evidencias','Brechas','Informes','Dashboard']:
    page.get_by_role('button',name=n,exact=True).click();assert page.locator('h1').is_visible()
    print('PASS section navigation')
    page.set_viewport_size({'width':320,'height':850}); assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.get_by_role('button',name='Menú',exact=True).click();page.get_by_role('button',name='Cuestionario',exact=True).click();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    print('PASS 320 px viewport smoke test')
    assert not errors,errors
    print('PASS no JavaScript page errors in exercised paths')
    browser.close()
