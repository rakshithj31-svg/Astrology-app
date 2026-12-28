import json,re,os,urllib.request as U,urllib.error
from playwright.sync_api import sync_playwright as P
A='http://127.0.0.1:9099/identitytoolkit.googleapis.com';F='http://127.0.0.1:8080/v1/projects/demo-astro/databases/(default)/documents'
s=open('index.html').read();s=s.replace("FB={key:'',project:'',a:'https://identitytoolkit.googleapis.com',t:'https://securetoken.googleapis.com',f:'https://firestore.googleapis.com'}","FB={key:'fake',project:'demo-astro',a:'%s',t:'http://127.0.0.1:9099/securetoken.googleapis.com',f:'http://127.0.0.1:8080'}"%A);assert "key:'fake'" in s
os.makedirs('site',exist_ok=True);os.makedirs('shots',exist_ok=True);open('site/index.html','w').write(s)
def h(m,u,b=None,t=None):
    q=U.Request(u,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'content-type':'application/json',**({'authorization':'Bearer '+t} if t else {})})
    try:
        r=U.urlopen(q);return r.status,json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:return e.code,e.read()[:200]
fails=[]
def ck(n,ok,x=''):
    print('PASS' if ok else 'FAIL',n,x if not ok else '');ok or fails.append(n)
def oob(mail,kind):
    c=[o for o in h('GET','http://127.0.0.1:9099/emulator/v1/projects/demo-astro/oobCodes')[1]['oobCodes'] if o['email']==mail and o['requestType']==kind];return c[-1]['oobLink'] if c else None
import subprocess,time
srv=subprocess.Popen(['python3','-m','http.server','8765','-d','site'],stderr=subprocess.DEVNULL);time.sleep(1)
with P() as p:
    b=p.chromium.launch()
    def ph():
        g=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Kolkata').new_page();g.on('pageerror',lambda e:(print('PAGEERR',e),fails.append('pageerror')));g.on('response',lambda r:r.status>=400 and print('Error-http',r.status,r.request.method,r.url[:140],r.text()[:200].replace(chr(10),' ')));g.on('requestfailed',lambda r:print('Error-net',r.method,r.url[:140],r.failure));g.on('console',lambda m:m.type=='error' and print('Error-con',m.text[:250]));g.set_default_timeout(8000);g.goto('http://127.0.0.1:8765/');return g
    go=lambda g,v:(g.evaluate(f"location.hash='{v}'"),g.wait_for_timeout(500))
    shot=lambda g,n:g.screenshot(path=f'shots/{n}.png')
    def signup(g,name,mob,mail,pw,via=True):
        if not via: go(g,'account')
        g.click('#tup');g.fill('#aname',name);g.fill('#amob',mob);g.fill('#amail',mail);g.fill('#apass',pw)
    g=ph();shot(g,'1home')
    go(g,'owner');ck('owner page closed to visitors',not g.is_visible('#v-owner') and g.is_visible('#a-out'))
    go(g,'book');g.click('#slots button >> nth=1');g.fill('#cname','Lakshmi');g.fill('#mob','9000000001');g.click('#bk');g.wait_for_timeout(300)
    ck('booking asks for login',g.is_visible('#a-out'));shot(g,'2login')
    signup(g,'Lakshmi','9000000001','lak@example.com','short');g.click('#ago');ck('weak password refused','8 characters' in g.inner_text('#amsg'))
    g.fill('#apass','Lotus12345');g.click('#ago');ck('consent needed','privacy' in g.inner_text('#amsg'));g.check('#aok');shot(g,'3create');g.click('#ago');g.wait_for_timeout(1500);print('Error? msg:',g.inner_text('#amsg') if g.is_visible('#amsg') else '-');g.wait_for_selector('#a-ver:not([hidden])');shot(g,'4verify')
    g.click('#vdone');g.wait_for_timeout(700);ck('unverified stays out','Not confirmed' in g.inner_text('#vst'))
    U.urlopen(oob('lak@example.com','VERIFY_EMAIL'));g.click('#vdone');g.wait_for_timeout(1200)
    ck('returns to booking with details kept',g.is_visible('#v-book') and g.input_value('#cname')=='Lakshmi' and g.locator('#slots [aria-pressed=true]').count()==1)
    g.click('#bk');g.wait_for_timeout(1200);ck('booking sent','Request sent' in g.inner_text('#bmsg'),g.inner_text('#bmsg'));ck('shown in my bookings','Waiting for reply' in g.inner_text('#mine'));g.evaluate("document.getElementById('mine').scrollIntoView()");shot(g,'5mine')
    g.reload();g.wait_for_timeout(1200);ck('stays logged in','Lakshmi' in g.inner_text('#acbar') or 'Lakshmi' in g.evaluate("document.getElementById('acn').textContent"))
    go(g,'owner');ck('customer cannot open owner page',not g.is_visible('#v-owner'))
    # second user attacks
    def raw(mail,verify=True):
        j=h('POST',A+'/v1/accounts:signUp?key=fake',{'email':mail,'password':'Lotus12345','returnSecureToken':True})[1]
        if verify:
            h('POST',A+'/v1/accounts:sendOobCode?key=fake',{'requestType':'VERIFY_EMAIL','idToken':j['idToken']});U.urlopen(oob(mail,'VERIFY_EMAIL'))
            j=h('POST',A+'/v1/accounts:signInWithPassword?key=fake',{'email':mail,'password':'Lotus12345','returnSecureToken':True})[1]
        return j['localId'],j['idToken']
    S=lambda v:{'stringValue':v}
    def bk(uid,**k):
        f=dict(uid=S(uid),name=S('X'),mobile=S('9000000009'),service=S('Vastu advice'),day=S('2027-01-05'),time=S('9:00 am'),how=S('Phone call'),price={'integerValue':'1'},code=S(''),status=S('new'));f.update(k);return {'fields':f}
    ub,tb=raw('bad@example.com');uv,tv=raw('unv@example.com',False)
    docs=h('GET',F+'/bookings',t='owner')[1]['documents'];bid=docs[0]['name'].split('/')[-1];ul=docs[0]['fields']['uid']['stringValue']
    own={'fields':{'name':S('Z'),'mobile':S('9000000009'),'email':S('bad@example.com'),'sms':{'booleanValue':False}}}
    for n,a in {'read other booking':('GET',F+'/bookings/'+bid),'list all bookings':('GET',F+'/bookings'),'read other profile':('GET',F+'/users/'+ul),'list customers':('GET',F+'/users'),'edit other profile':('PATCH',F+'/users/'+ul,own),'make self admin':('PATCH',F+'/admins/'+ub,{'fields':{'x':S('1')}}),'confirm booking':('PATCH',F+'/bookings/'+bid+'?updateMask.fieldPaths=status',{'fields':{'status':S('confirmed')}}),'delete other booking':('DELETE',F+'/bookings/'+bid),'book as another person':('POST',F+'/bookings',bk(ul)),'book as already confirmed':('POST',F+'/bookings',bk(ub,status=S('confirmed'))),'book with extra field':('POST',F+'/bookings',bk(ub,evil=S('1'))),'huge name':('POST',F+'/bookings',bk(ub,name=S('x'*5000))),'fake email in profile':('PATCH',F+'/users/'+ub,{'fields':{**own['fields'],'email':S('lak@example.com')}}),'write elsewhere':('POST',F+'/other',{'fields':{}}),'give self premium':('PATCH',F+'/premium/'+ub,{'fields':{'until':S('2030-01-01')}}),'see other premium':('GET',F+'/premium/'+ul),'list premium':('GET',F+'/premium'),'read block list':('GET',F+'/blocked')}.items():
        c=h(a[0],a[1],a[2] if len(a)>2 else None,tb)[0];ck('blocked: '+n,c==403,c)
    ck('blocked: no login',h('GET',F+'/bookings/'+bid)[0] in(401,403));ck('blocked: unverified booking',h('POST',F+'/bookings',bk(uv),tv)[0]==403)
    ck('own booking allowed',h('POST',F+'/bookings',bk(ub),tb)[0]==200)
    # admin
    ua,ta=raw('admin@example.com');h('PATCH',F+'/admins/'+ua,{'fields':{'x':S('1')}},'owner')
    a=ph();go(a,'account');a.fill('#amail','admin@example.com');a.fill('#apass','wrong1234');a.click('#ago');a.wait_for_timeout(500);ck('wrong password message','wrong' in a.inner_text('#amsg'))
    a.fill('#apass','Lotus12345');a.click('#ago');a.wait_for_timeout(1200);ck('admin sees owner button',a.is_visible('#pown'));a.fill('#pname','Abindra');a.fill('#pmob','9000000002');a.click('#psave');a.wait_for_timeout(900);ck('profile saved','Saved' in a.inner_text('#pst'),a.inner_text('#pst'));shot(a,'6account')
    a.click('#pown');a.wait_for_timeout(1500);t=a.inner_text('#v-owner');ck('owner warned about changed price','Price does not match' in t);ck('admin sees booking from another phone','Lakshmi' in t and '9000000001' in t);a.evaluate("document.getElementById('obst').scrollIntoView()");shot(a,'7owner')
    a.locator('#obs .card',has_text='Lakshmi').locator('[data-set=confirmed]').click();a.wait_for_timeout(1200)
    go(g,'home');go(g,'book');g.wait_for_timeout(700);ck('customer sees Confirmed','Confirmed' in g.inner_text('#mine'))
    a.locator('#ous .dy',has_text='Lakshmi').locator('[data-pm]').click();a.wait_for_timeout(1200);ck('owner gives premium','Premium until' in a.inner_text('#ous'))
    g.reload();g.wait_for_timeout(1200);go(g,'premium');ck('customer has premium','Premium is on' in g.inner_text('#v-premium') and 'Active until' in g.inner_text('#v-premium'));shot(g,'8premium')
    a.locator('#ous .dy',has_text='Lakshmi').locator('[data-pm]').click();a.wait_for_timeout(1200);g.reload();g.wait_for_timeout(1200);ck('premium can be ended','Go deeper' in g.inner_text('#v-premium'));ck('no preview switch when live',g.locator('[data-pv]').count()==0)
    go(g,'book');a.locator('#ous .dy',has_text='Lakshmi').locator('[data-blk]').click();a.wait_for_timeout(1000);ck('block shows','Unblock' in a.inner_text('#ous'))
    g.click('#slots button >> nth=2');g.click('#bk');g.wait_for_timeout(900);ck('blocked customer cannot book','not allowed' in g.inner_text('#bmsg'),g.inner_text('#bmsg'))
    go(g,'account');g.fill('#dpass','wrong');g.click('#dgo');g.wait_for_timeout(500);ck('delete needs password','wrong' in g.inner_text('#dst'))
    g.fill('#dpass','Lotus12345');g.click('#dgo');g.wait_for_timeout(1500);left=json.dumps(h('GET',F+'/bookings',t='owner')[1])+json.dumps(h('GET',F+'/users',t='owner')[1]);ck('account deletion removes data','Lakshmi' not in left and g.is_visible('#a-out'))
    g.fill('#amail','admin@example.com');g.click('#aforgot');g.wait_for_timeout(600);ck('password reset sent',bool(oob('admin@example.com','PASSWORD_RESET')));g.fill('#amail','nobody@example.com');g.click('#aforgot');g.wait_for_timeout(600);ck('reset does not reveal accounts','If this email' in g.inner_text('#amsg'),g.inner_text('#amsg'))
    a.click('nav a >> nth=0');go(a,'account');a.locator('#a-in [data-out]').click();a.wait_for_timeout(300);go(a,'owner');ck('logout closes owner page',not a.is_visible('#v-owner') and not a.evaluate("document.getElementById('obs').textContent+document.getElementById('ous').textContent").strip())
srv.kill();print('FAILED' if fails else 'ALL OK',fails);open('shots/log.txt','w').write(str(fails) or 'ok')
