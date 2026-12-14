from browser import *
with sync_playwright() as pw:
 b,a=abrir(pw,1460,900,game='../Arte/Nube/Nube2025.html')
 for n in ['Casco','Castillo','Subida','Azogue','Museo','El Salvador','Barbacana','Trigo']:
  a.get_by_role('button',name=n,exact=True).click(timeout=5000)
  a.wait_for_timeout(200)
  a.screenshot(path='Web/Nube_'+n.replace(' ','_')+'.jpg',quality=95)
 a.locator('#top').click();a.locator('#mode').check();a.locator('#only').select_option('2')
 a.mouse.click(900,510);a.mouse.click(890,510);a.mouse.click(874,480);a.mouse.click(846,480)
 print(a.locator('#point').inner_text(),a.locator('#total').inner_text())
 b.close()
