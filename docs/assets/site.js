'use strict';
document.documentElement.classList.add('enhanced');
const $ = s => document.querySelector(s);
const menu = $('#toggle');
function showMenu(open) {
  menu.setAttribute('aria-expanded',String(open));
  $('#nav').classList.toggle('on',open);
}
menu.addEventListener('click',()=>showMenu(menu.getAttribute('aria-expanded')==='false'));
$('#nav').addEventListener('click',()=>showMenu(false));
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && menu.getAttribute('aria-expanded')==='true'){
    showMenu(false);
    menu.focus();
  }
});

function bibliography(){
  const search=$('#q'), year=$('#year'), kind=$('#kind'), reset=$('#reset');
  const params=new URLSearchParams(location.search);
  // Treat spaces, hyphens and punctuation alike, including in arXiv numbers.
  const norm=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const rows=Array.from(document.querySelectorAll('.record')).map(el=>({
    el,
    authors:el.dataset.authors.split('|'),
    text:norm([el.querySelector('h3').textContent,el.dataset.authors,el.querySelector('.venue').textContent,
        el.dataset.year,el.dataset.ids].join(' '))
  }));
  const sections=[...document.querySelectorAll('.year')];
  if(params.has('year')) year.value=params.get('year');
  if(params.has('kind')) kind.value=params.get('kind');
  let author=params.get('author')||'';
  search.value=author || params.get('q') || '';
  function filter(update){
    const query=norm(search.value).split(' ').filter(Boolean);
    let shown=0;
    for(const {el,authors,text} of rows){
      const ok=(!year.value || year.value===el.dataset.year) &&
        (!kind.value || kind.value===el.dataset.kind) &&
        (author ? authors.includes(author) : query.every(s=>text.includes(s)));
      el.hidden=!ok;
      if(ok) shown++;
    }
    sections.forEach(el=>el.hidden=!el.querySelector('.record:not([hidden])'));
    $('#results').textContent=shown+' of '+rows.length+' entries';
    $('#empty').hidden=shown>0;
    reset.hidden=!(search.value || year.value || kind.value);
    if(update){
      const args=new URLSearchParams();
      if(author) args.set('author',author);
      else if(search.value.trim()) args.set('q',search.value.trim());
      if(year.value) args.set('year',year.value);
      if(kind.value) args.set('kind',kind.value);
      const u=new URL(location.href);
      u.search=args.toString();
      u.hash='';
      if(location.protocol!=='file:') history.replaceState(null,'',u);
    }
  }
  search.addEventListener('input',()=>{author='';filter(true)});
  for(const field of [year,kind]) field.addEventListener('change',()=>filter(true));
  reset.addEventListener('click',()=>{
    search.value=kind.value=year.value=author='';
    filter(true);
    search.focus();
  });
  filter(false);
  // Each citation is ordinary, selectable text, even without clipboard access.
  document.addEventListener('click',async e=>{
    const button=e.target.closest('.copy');
    if(!button) return;
    const pre=button.nextElementSibling;
    try{
      await navigator.clipboard.writeText(pre.textContent);
      button.textContent='Copied';
    }catch{
      const range=document.createRange();
      range.selectNodeContents(pre);
      const selection=window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent='Selected';
    }
    setTimeout(()=>button.textContent='Copy',2000);
  });
}
if($('#filters'))bibliography();
