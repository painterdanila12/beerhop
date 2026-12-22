/* «Для кого»: карусель по кругу. В центре одно фото, соседние полупрозрачные. */
(() => {
const calm=matchMedia('(prefers-reduced-motion:reduce)');
const mod=(a,n)=>((a%n)+n)%n;
document.querySelectorAll('[data-who]').forEach(s=>{
  const box=s.querySelector('.who__loop'),cards=[...box.children],N=cards.length,out=s.querySelector('.who__n'),[prev,next]=s.querySelectorAll('.who__btn');
  s.classList.add('who--on');
  // pos — где карусель сейчас (дробное), to — куда едет. Оба растут без предела, круг получается через остаток от N
  let pos=0,to=0,raf=0,last=0,w=1;
  const step=()=>w*.97;
  const draw=()=>{
    cards.forEach((c,k)=>{
      const o=mod(k-pos+N/2,N)-N/2,a=Math.abs(o),n=Math.min(a,1);
      c.style.transform=`translateX(${o*step()}px)`;
      c.style.zIndex=10-Math.round(a*2);
      c.style.visibility=a<1.95?'visible':'hidden';
      c.style.opacity=`calc((1 - ${n}*var(--fade))*${a>1?Math.max(0,2-a):1})`; // --fade в site.css: насколько гаснут соседи
      c.firstChild.style.transform=`scale(${1-.12*n})`;
      c.lastChild.style.opacity=Math.max(0,1-a*2.2);
    });
  };
  const say=()=>{const i=mod(to,N);out.textContent=`${i+1} ${out.dataset.of} ${N}`;cards.forEach((c,k)=>c.setAttribute('aria-hidden',k!==i))};
  const tick=t=>{
    const dt=Math.min(.05,(t-last)/1000||.016);last=t;
    pos+=(to-pos)*(1-Math.exp(-dt*8));
    if(Math.abs(to-pos)<.0015){pos=to=mod(to,N);raf=0;draw();return}
    draw();raf=requestAnimationFrame(tick);
  };
  const run=()=>{say();if(calm.matches){pos=to=mod(to,N);draw();return}if(!raf){last=performance.now();raf=requestAnimationFrame(tick)}};
  const go=d=>{to+=d;run()};
  prev.onclick=()=>go(-1);next.onclick=()=>go(1);
  box.addEventListener('keydown',e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();go(d)}});

  // палец или мышь: карточка идёт точно за рукой, вертикальная прокрутка страницы не мешает
  let d=null;
  box.addEventListener('pointerdown',e=>{if(e.button||d)return;cancelAnimationFrame(raf);raf=0;d={id:e.pointerId,x:e.clientX,p:pos,dx:0,t:e.timeStamp}});
  box.addEventListener('pointermove',e=>{
    if(!d||e.pointerId!==d.id)return;d.dx=e.clientX-d.x;
    if(Math.abs(d.dx)>6&&!box.hasPointerCapture(d.id))box.setPointerCapture(d.id);
    pos=d.p-Math.max(-1,Math.min(1,d.dx/step()));draw();
  });
  const up=(e,cancel)=>{
    if(!d||e.pointerId!==d.id)return;const {dx,p,t}=d;d=null;
    const fast=Math.abs(dx)/Math.max(1,e.timeStamp-t)>.35&&Math.abs(dx)>16;
    if(cancel)to=Math.round(p);
    else if(Math.abs(dx)<=6){ // нажатие на полупрозрачного соседа
      const r=box.getBoundingClientRect(),x=e.clientX-r.left-r.width/2;to=Math.round(p)+(Math.abs(x)>w/2?Math.sign(x):0);
    }else to=Math.round(p)+(fast||Math.abs(dx)>step()*.2?-Math.sign(dx):0);
    run();
  };
  box.addEventListener('pointerup',e=>up(e));box.addEventListener('pointercancel',e=>up(e,true));
  box.addEventListener('lostpointercapture',e=>up(e,true));

  // свайп двумя пальцами по тачпаду: один жест — одна карточка
  let quiet=0,armed=true;
  box.addEventListener('wheel',e=>{
    if(Math.abs(e.deltaX)<=Math.abs(e.deltaY))return;e.preventDefault();
    clearTimeout(quiet);quiet=setTimeout(()=>armed=true,140);
    if(armed&&Math.abs(e.deltaX)>8){armed=false;go(Math.sign(e.deltaX))}
  },{passive:false});

  // все фото грузятся заранее, когда раздел уже близко
  const near=new IntersectionObserver(([e])=>{if(e.isIntersecting){near.disconnect();box.querySelectorAll('img').forEach(i=>i.loading='eager')}},{rootMargin:'800px'});
  near.observe(s);
  const size=new ResizeObserver(()=>{w=cards[0].offsetWidth;draw()});size.observe(box);
  w=cards[0].offsetWidth;draw();say();
});
})();
