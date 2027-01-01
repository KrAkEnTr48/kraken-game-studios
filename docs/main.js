'use strict';
(() => {
const $=s=>document.getElementById(s), q=(s)=>Array.from(document.querySelectorAll(s));
const roles=window.studioRoles;
const departments={
 P:['Production','Yapım'],D:['Game design','Oyun tasarımı'],G:['Engineering','Yazılım'],W:['World & AI','Dünya ve yapay zekâ'],A:['Art','Görsel sanatlar'],M:['Motion & sound','Animasyon ve ses'],U:['Interface','Arayüz'],N:['Multiplayer','Çok oyunculu'],Q:['Quality','Kalite kontrol'],R:['Release','Yayın']
};
let tr=(new URLSearchParams(location.search).get('lang')||navigator.language||'en').toLowerCase().startsWith('tr');
let role=roles.find(r=>r.id==='A3'), mode='chat';
const T=(en,t)=>tr?t:en;
const labels=q('[data-tr]').map(e=>[e,e.innerText.trim().replace(/\s+/g,' ')]);
const altEl=document.querySelector('[data-alt]'), origAlt=altEl.alt;
const tabIds=['chat','codex','local'];
function task(){return ['$kraken-game-studios',T(role.title,role.tr),T(role.assignment,role.taskTR),T(role.acceptance,role.checkTR)].join('\n\n')}
function choose(r){
 role=r;
 $('code').textContent=role.id+'  /  '+departments[role.id[0]][+tr];
 $('name').textContent=T(role.title,role.tr);
 $('job').textContent=T(role.assignment,role.taskTR);
 $('proof').textContent=T(role.acceptance,role.checkTR);
 q('#roles button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===r.id)));
}
function team(key,select){
 q('#teams button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.key===key)));
 const subset=roles.filter(r=>r.id[0]===key);
 $('roles').replaceChildren(...subset.map(r=>{
   const b=document.createElement('button'),s=document.createElement('span');
   s.textContent=r.id;b.dataset.id=r.id;
   b.append(s,document.createTextNode(T(r.title,r.tr)));
   b.onclick=()=>choose(r);return b;
 }));
 choose(select||subset[0]);
}
function usage(){
 tabIds.forEach(id=>$(id).setAttribute('aria-pressed',String(id===mode)));
 const how={
 chat:T(['Download kraken-game-studios.zip and keep it zipped.','In ChatGPT, open Plugins, then Skills. Select Add and Upload from your computer if available.','Choose the ZIP and review the import. In a new chat, select Kraken Game Studios and paste the prompt.'],
 ['kraken-game-studios.zip dosyasını indir. Arşivi açma.','ChatGPT’de Plugins bölümünden Skills sekmesine git. Varsa Add menüsünden Upload from your computer seçeneğini kullan.','ZIP dosyasını seç ve içeri aktarmayı kontrol et. Yeni bir sohbette Kraken Game Studios’u seçip komutu yapıştır.']),
 codex:T(['Download the skill ZIP and extract it once.','Put the folder containing SKILL.md at ~/.agents/skills/kraken-game-studios/ or in your project under .agents/skills/.','Open Codex, type $ and select kraken-game-studios. Try the example prompt.'],
 ['Kurulum ZIP’ini indir ve bir kez aç.','SKILL.md içeren klasörü ~/.agents/skills/kraken-game-studios/ yoluna veya projenin .agents/skills/ klasörüne yerleştir.','Codex’te $ yazıp kraken-game-studios’u seç. Örnek komutu dene.']),
 local:T(['Extract the ZIP. Install Python 3.9 or later.','Open a terminal in the folder containing SKILL.md. Run the examples below. On Windows, use py instead of python3.','These tools run locally. Modeling also needs Blender with glTF support. The tracker itself does not run AI agents.'],
 ['ZIP’i aç. Python 3.9 veya üstünü kullan.','SKILL.md dosyasının olduğu klasörde terminali aç ve örnekleri çalıştır. Windows’ta python3 yerine py kullanabilirsin.','Bu araçlar yerel çalışır. Model üretimi için glTF destekli Blender da gerekir. Görev takip aracı tek başına yapay zekâ ajanı başlatmaz.'])
 };
 const ol=document.createElement('ol');
 for(const s of how[mode]){const li=document.createElement('li');li.textContent=s;ol.append(li)}
 $('instructions').replaceChildren(ol);
 $('prompt').textContent=mode==='local'?'python3 scripts/studio.py catalog --profile art\n\npython3 scripts/waves.py --seed 22 --players 5 --waves 4':
 '$kraken-game-studios\n\n'+T('Build an original harbor defense game with four waves and one rechargeable pulse. Give the player a reason to leave the gate. Use keyboard and touch controls. Test victory, defeat and retry, then report what you verified.',
 'Dört dalgalı özgün bir liman savunma oyunu geliştir. Yeniden dolan bir şok yeteneği ekle. Oyuncuya kapıdan uzaklaşması için bir sebep ver. Klavye ve dokunmatik kontrol sun. Kazanma, yenilme ve tekrar oynama akışlarını test et. Doğruladığın sonuçları bildir.');
}
function language(value){
 tr=value;document.documentElement.lang=tr?'tr':'en';
 document.title='Kraken Game Studios · '+T('Open-source game development skill','Açık kaynak oyun geliştirme aracı');
 $('english').setAttribute('aria-pressed',String(!tr));$('turkish').setAttribute('aria-pressed',String(tr));
 for(const [el,en] of labels)el.textContent=T(en,el.dataset.tr);
 altEl.alt=T(origAlt,altEl.dataset.alt);
 q('a.demo').forEach(el=>el.href='./demo.html?lang='+(tr?'tr':'en'));
 $('teams').replaceChildren(...Object.entries(departments).map(([id,names])=>{
   const b=document.createElement('button');b.textContent=names[+tr];b.dataset.key=id;
   b.onclick=()=>team(id);return b;
 }));
 team(role.id[0],role);usage();
}
async function copy(btn,content){
 try{
  await navigator.clipboard.writeText(content);
  const orig=labels.find(([el])=>el===btn)[1];
  btn.textContent=T('Copied','Kopyalandı');
  setTimeout(()=>{btn.textContent=T(orig,btn.dataset.tr)},1700);
 }catch(_){
  $('fallback').value=content;$('manual').showModal();$('fallback').select();
 }
}
$('close').onclick=()=>$('manual').close();
$('english').onclick=()=>language(false);$('turkish').onclick=()=>language(true);
$('rolecopy').onclick=()=>copy($('rolecopy'),task());$('promptcopy').onclick=()=>copy($('promptcopy'),$('prompt').textContent);
tabIds.forEach(id=>$(id).onclick=()=>{mode=id;usage()});
language(tr);
})();
