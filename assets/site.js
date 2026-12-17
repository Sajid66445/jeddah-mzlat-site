(function(){
 document.querySelectorAll('form.quote').forEach(function(f){
  f.addEventListener('submit',function(e){
   e.preventDefault();
   var g=function(n){var el=f.elements[n];return el?el.value:''};
   var msg='السلام عليكم، أريد عرض سعر.\nالاسم: '+g('n')+'\nالحي: '+g('d')+'\nالخدمة: '+g('s')+(g('t')?'\nتفاصيل: '+g('t'):'');
   window.open('https://wa.me/'+f.getAttribute('data-wa')+'?text='+encodeURIComponent(msg),'_blank','noopener');
  });
 });
 var d=document.querySelector('details.mnav');
 if(d){d.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){d.removeAttribute('open')})});}

 var data=null;
 function norm(t){return (t||'').replace(/[ً-ْـ]/g,'').replace(/[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').toLowerCase()}
 function load(cb){if(data)return cb();fetch('/search.json').then(function(r){return r.json()}).then(function(j){data=j;cb()}).catch(function(){data=[];cb()})}
 document.querySelectorAll('[data-search]').forEach(function(inp){
  var list=inp.parentNode.querySelector('.sres');
  inp.addEventListener('input',function(){
   var q=norm(inp.value.trim());
   if(!q){list.hidden=true;list.innerHTML='';return}
   load(function(){
    var res=data.filter(function(x){return norm(x.t+' '+x.d).indexOf(q)>-1}).slice(0,6);
    list.innerHTML='';
    if(!res.length){var li=document.createElement('li');li.textContent='لا توجد نتائج';list.appendChild(li)}
    res.forEach(function(x){var li=document.createElement('li');var a=document.createElement('a');a.href=x.u;a.textContent=x.t;li.appendChild(a);list.appendChild(li)});
    list.hidden=false;
   });
  });
  document.addEventListener('click',function(e){if(!inp.parentNode.contains(e.target))list.hidden=true});
 });

 var nums=document.querySelectorAll('[data-count]');
 if(nums.length&&'IntersectionObserver' in window&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches){
  var ar=function(n){return String(n).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[d]})};
  var run=function(el){
   var to=parseInt(el.getAttribute('data-count'),10),t0=null,dur=1600;
   var step=function(t){if(!t0)t0=t;var k=Math.min(1,(t-t0)/dur);k=1-Math.pow(1-k,3);el.textContent=ar(Math.round(to*k));if(k<1)requestAnimationFrame(step)};
   el.textContent=ar(0);requestAnimationFrame(step);
  };
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);run(e.target)}})},{threshold:.4});
  nums.forEach(function(n){io.observe(n)});
 }
})();
