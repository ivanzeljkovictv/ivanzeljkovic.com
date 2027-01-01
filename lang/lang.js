/* Jezici sajta: SR / EN / DE / AR. Učitava se odmah posle <body>, pre sadržaja, da strana ne trepne na pogrešnom jeziku. */
(function(){
  var L=['sr','en','de','ar'],b=document.body,h=document.documentElement,T=document.title,cur;
  function get(k,s){try{return s.getItem(k)}catch(e){return null}}
  function mark(){
    document.querySelectorAll('.lang button').forEach(function(x){
      var on=x.getAttribute('data-set')===cur;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)});
  }
  function set(l){
    cur=l;
    L.forEach(function(x){b.classList.toggle('lang-'+x,x===l)});
    h.lang=l;h.dir=l==='ar'?'rtl':'ltr';
    document.title=h.getAttribute('data-title-'+l)||T;
    try{localStorage.setItem('lang',l)}catch(e){}
    mark();
    document.dispatchEvent(new Event('langset'));
  }
  var s=null,f=b.getAttribute('data-force'),n=(navigator.language||'').toLowerCase();
  try{s=get('lang',localStorage)}catch(e){}
  /* Strane /en/, /de/ i /ar/ na blogu otvaraju se na svom jeziku, osim ako je posetilac u ovoj poseti sam izabrao drugi. */
  var picked=null;try{picked=get('langPicked',sessionStorage)}catch(e){}
  if(f&&!picked)s=f;
  if(L.indexOf(s)<0)s=/^(sr|hr|bs|me|sh)/.test(n)?'sr':/^de/.test(n)?'de':/^ar/.test(n)?'ar':'en';
  set(s);
  document.addEventListener('DOMContentLoaded',mark);
  document.addEventListener('click',function(e){
    var x=e.target.closest&&e.target.closest('.lang button');if(!x)return;
    try{sessionStorage.setItem('langPicked','1')}catch(e){}
    set(x.getAttribute('data-set'));
  });
})();
