# Runs every browser test as a returning visitor who keeps the settings panels open on a phone.
# A test about the folded state sets TSL_FOLDED=1 in os.environ before launching.
import os
try:
    from playwright.sync_api import Browser
    S="try{if(!localStorage.getItem('twlab-sets'))localStorage.setItem('twlab-sets','{\"all\":1}')}catch(e){}"
    nc=Browser.new_context; np=Browser.new_page
    def ctx(self,*a,**k):
        c=nc(self,*a,**k)
        if not os.environ.get('TSL_FOLDED'): c.add_init_script(S)
        return c
    def page(self,*a,**k):
        p=np(self,*a,**k)
        if not os.environ.get('TSL_FOLDED'): p.add_init_script(S)
        return p
    Browser.new_context=ctx; Browser.new_page=page
except Exception: pass
