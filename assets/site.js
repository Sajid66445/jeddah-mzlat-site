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
})();
