# Fabrique les versions démo d'ImmoGestion et de Dépôt de Boissons à partir des vraies applis.
# Usage (depuis le dossier du site) :
#   python3 tools/make_demos.py CHEMIN/immogestion-gabon/index.html CHEMIN/depot-boissons/index.html
#
# Chaque démo :
#  - enregistre ses données sous d'autres noms que la vraie appli (aucun risque pour les vraies données) ;
#  - n'installe ni service worker ni manifeste (elle ne remplace jamais la vraie appli sur l'appareil) ;
#  - se remplit toute seule de données fictives à la première ouverture ;
#  - affiche un bandeau « Version de démonstration » avec « Recharger la démo ».
import re, sys, os

def banner(keys, prefixes, idb, note=''):
    js = ("(function(){try{" +
          "".join(f"localStorage.removeItem('{k}');" for k in keys) +
          (f"Object.keys(localStorage).filter(k=>{'||'.join(f'k.startsWith(\"{p}\")' for p in prefixes)}).forEach(k=>localStorage.removeItem(k));" if prefixes else "") +
          "".join(f"indexedDB.deleteDatabase('{d}');" for d in idb) +
          "}catch(e){}location.reload()})()")
    return '''<div id="demo-bandeau" style="position:fixed;left:0;right:0;bottom:0;z-index:99999;box-shadow:0 -2px 8px rgba(0,0,0,.15);background:#f4c430;color:#2b2100;font:600 14px/1.35 system-ui,sans-serif;padding:8px 12px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;justify-content:center;text-align:center">
<span>Version de démonstration : toutes les données sont fictives.{note}</span>
<button type="button" onclick="if(confirm('Remettre la démo à zéro ?')){js}" style="font:inherit;background:#2b2100;color:#fff;border:0;border-radius:6px;padding:4px 10px;cursor:pointer">Recharger la démo</button></div>
<script>document.body.style.paddingBottom='48px'</script>
'''.replace('{js}', js.replace('"', '&quot;')).replace('{note}', note)

def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90])
    return s.replace(a, b)

def add_banner(s, html):
    m = re.search(r'<body[^>]*>', s); assert m
    return s[:m.end()] + '\n' + html + s[m.end():]

# ---------------------------------------------------------------- ImmoGestion
def immogestion(src, dst):
    s = open(src, encoding='utf-8').read()
    # 1) Stockage séparé
    s = rep(s, "const KEYS = { studios: 'immo_studios', payments: 'immo_payments', history: 'immo_history', settings: 'immo_settings', compta: 'immo_compta' };",
               "const KEYS = { studios: 'immodemo_studios', payments: 'immodemo_payments', history: 'immodemo_history', settings: 'immodemo_settings', compta: 'immodemo_compta' };")
    s = rep(s, "const FLAG = 'immo_demo_purged';", "const FLAG = 'immodemo_purged';")
    s = rep(s, "const k = 'immo__test';", "const k = 'immodemo__test';")
    s = rep(s, "const DEMO = false;", "const DEMO = true;")
    assert "'immo_" not in s, "une clé de la vraie appli reste dans la démo"
    # 2) Ne jamais effacer les données fictives (nettoyage prévu pour la vraie appli)
    s = rep(s, "        purgeLegacyDemo();\n", "")
    # 3) Premier lancement : données de démonstration
    s = rep(s, "        if (r.studios.missing && r.payments.missing && r.history.missing) {\n            applyData(emptyData());\n            saveAppData();\n            return;\n        }",
               "        if (r.studios.missing && r.payments.missing && r.history.missing) {\n            applyData(emptyData());\n            loadDemo();\n            syncCompta();\n            saveAppData();\n            return;\n        }")
    # 4) Numéros fictifs (évite d'envoyer des relances WhatsApp à de vraies personnes)
    n = [0]
    def fake(m):
        n[0] += 1; return f'tenantPhone: "+24100000{n[0]:03d}"'
    s = re.sub(r'tenantPhone: "\+241\d{8}"', fake, s)
    s = rep(s, 'agencyName: "SCI IMMO GABON"', 'agencyName: "AGENCE DÉMO"')
    s = rep(s, 'agencyPhone: "+241 77 40 00 00"', 'agencyPhone: "+241 00 00 00 00"')
    s = rep(s, 'agencyAddress: "Avenue Bouet, BP 1420 Libreville, Gabon"', 'agencyAddress: "Libreville, Gabon (adresse fictive)"')
    s = rep(s, 'agencyNif: "NIF 790432-A / RCCM 2021-B-1092"', 'agencyNif: "NIF / RCCM fictifs"')
    # 5) Pas d'installation ni de service worker, icônes de la vraie appli
    s = rep(s, '    <link rel="manifest" href="manifest.webmanifest">\n', '')
    s = rep(s, "if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {\n        navigator.serviceWorker.register('sw.js')",
               "if (false) {\n        navigator.serviceWorker.register('sw.js')")
    s = s.replace('href="icon-192.png"', 'href="/Immogestion-gabon/icon-192.png"').replace('href="apple-touch-icon.png"', 'href="/Immogestion-gabon/apple-touch-icon.png"')
    s = re.sub(r'<title>[^<]*</title>', '<title>ImmoGestion Gabon – Démo</title>', s, count=1)
    s = add_banner(s, banner([], ['immodemo_'], []))
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- Dépôt de Boissons
DEPOT_SEED = r"""
/* ---------- DÉMO : données fictives créées avec les fonctions de l'appli ---------- */
function seedDemo(){
 D=fresh();const c=D.cfg;Object.assign(c,{nom:'Dépôt Démo',adresse:'Libreville (adresse fictive)',tel:'',pied:'Merci ! (reçu de démonstration)'});
 D.fournisseurs=[{id:'f0',nom:'Distributeur Démo',tel:'',adresse:'Libreville',note:'Fournisseur fictif'}];
 D.clients=[{id:'c0',nom:'Client comptoir',tel:'',remise:0},{id:'c1',nom:'Bar Le Palmier (démo)',tel:'',remise:0},{id:'c2',nom:'Snack Chez Ida (démo)',tel:'',remise:0},{id:'c3',nom:'Maquis La Détente (démo)',tel:'',remise:0}];
 D.produits.forEach((p,i)=>{p.pa=6000+(i*7%9)*500;p.pv=p.pa+500+(i%3)*100});save();localStorage.setItem('depot_demo_debut',Date.now());
 let s=7;const rnd=()=>{s=(s*16807)%2147483647;return(s-1)/2147483646};const ri=(a,b)=>a+Math.floor(rnd()*(b-a+1));
 const day=k=>{const d=new Date();d.setDate(d.getDate()-k);return ymd(d)};
 const setv=(sel,v)=>{const e=$('#modal '+sel);if(e)e.value=v};
 const oc=window.confirm;window.confirm=()=>true;
 try{
  const act=D.produits.filter(p=>p.actif),stk={};
  ACT.rDep();setv('#rdt',day(24));setv('#rdl','Apport de départ (démo)');setv('#rdm',6000000);setv('#rdc','APP');setv('#rmo','Banque');ACT.rDepSave();closeM();
  ACT.rStock();setv('#rdt',day(24));act.forEach(p=>{const q=ri(15,40);stk[p.id]=q;setv(`[data-xsq="${p.id}"]`,q)});ACT.rStockSave();
  [[16,'FD-1021','Banque'],[6,'FD-1047','Banque']].forEach(([k,f,m])=>{ACT.rAchat();setv('#rdt',day(k));setv('#rfa',f);setv('#rmo',m);setv('#rtr',15000);
   act.forEach(p=>{if(rnd()<.6){const q=ri(10,25);stk[p.id]+=q;setv(`[data-xaq="${p.id}"]`,q)}});ACT.rAchatSave()});
  const modes=['Espèces','Espèces','Airtel Money','Moov Money'];
  for(let k=21;k>=0;k--){for(let j=ri(1,3);j>0;j--){ACT.rVente();setv('#rdt',day(k));setv('#rcl','c'+ri(0,3));setv('#rmo',k?modes[ri(0,3)]:modes[ri(2,3)]);
   let n=0;act.forEach(p=>{if(rnd()<.18&&stk[p.id]>3){const q=ri(1,Math.min(6,stk[p.id]-2));stk[p.id]-=q;setv(`[data-xvq="${p.id}"]`,q);n++}});
   if(n)ACT.rVenteSave();closeM()}}
  [[20,'Loyer du dépôt (démo)',150000,'622','Banque'],[9,'Transport et livraison (démo)',25000,'618','Espèces'],[3,'Électricité (démo)',35000,'605','Banque']].forEach(([k,l,m,cpt,mo])=>{
   ACT.rDep();setv('#rdt',day(k));setv('#rdl',l);setv('#rdm',m);setv('#rdc',cpt);setv('#rmo',mo);ACT.rDepSave();closeM()});
  openM(`<input id="fond" value="${Math.max(0,balC('571'))}">`);ACT.openS();closeM();
 }finally{window.confirm=oc}
 const tt=$('#toast');if(tt)tt.style.display='none';st.rd=null;st.rc=null;page='dash';try{history.replaceState(null,'','#dash')}catch(e){}save();
}
/* La démo se remet à zéro 7 jours après sa première ouverture */
const debutDemo=+localStorage.getItem('depot_demo_debut')||0,finie=Date.now()-debutDemo>7*864e5;
if(!localStorage.getItem(KEY)||finie){IDB.clear().catch(()=>{});seedDemo()}
"""

def depot(src, dst):
    s = open(src, encoding='utf-8').read()
    s = rep(s, "const KEY='depot_boissons_v1';", "const KEY='depot_demo_v1';")
    s = rep(s, "indexedDB.open('depot_boissons_photos',1)", "indexedDB.open('depot_demo_photos',1)")
    s = rep(s, "const DEMO=false;", "const DEMO=true;")
    assert 'depot_boissons_v1' not in s and 'depot_boissons_photos' not in s
    s = rep(s, '<link rel="manifest" href="manifest.json">\n', '')
    s = rep(s, "if('serviceWorker' in navigator&&/^https?:/.test(location.protocol))navigator.serviceWorker.register(",
               "if(false)navigator.serviceWorker.register(")
    s = s.replace('href="icon-192.png"', 'href="/depot-boissons/icon-192.png"').replace('href="apple-touch-icon.png"', 'href="/depot-boissons/apple-touch-icon.png"')
    s = rep(s, '<title>Dépôt de Boissons</title>', '<title>Dépôt de Boissons – Démo</title>')
    # Données fictives : juste avant le premier affichage
    s = rep(s, "window.addEventListener('hashchange',", DEPOT_SEED + "window.addEventListener('hashchange',")
    s = add_banner(s, banner(['depot_demo_v1'], [], ['depot_demo_photos'], ' Remise à zéro tous les 7 jours.'))
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    immo_src, depot_src = sys.argv[1], sys.argv[2]
    immogestion(immo_src, 'demos/immogestion/index.html')
    depot(depot_src, 'demos/depot-boissons/index.html')
    print('Démos créées : demos/immogestion/ et demos/depot-boissons/')
