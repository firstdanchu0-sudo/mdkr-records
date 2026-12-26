/* MDKR Winter 2026 — isolated decoration, never touches #view or Supabase. */
(()=>{'use strict';
 if(document.getElementById('mdkr-winter-toggle'))return;
 const bar=document.querySelector('header .top');if(!bar)return;
 const html=document.documentElement, key='mdkr-winter-2026-enabled';
 let enabled=true;try{enabled=localStorage.getItem(key)!=='0'}catch{}
 const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
 const button=document.createElement('button');button.type='button';button.id='mdkr-winter-toggle';
 button.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v20M3.34 7l17.32 10M3.34 17 20.66 7M9 4l3 3 3-3M9 20l3-3 3 3M3.5 10.5l4-1.1-1.1-4M17.6 18.6l-1.1-4 4-1.1M3.5 13.5l4 1.1-1.1 4M17.6 5.4l-1.1 4 4 1.1"/></svg><span class="mdkr-winter-label">겨울</span>';
 bar.insertBefore(button,bar.querySelector('#account-area')||null);
 const canvas=document.createElement('canvas');canvas.id='mdkr-winter-snow';canvas.setAttribute('aria-hidden','true');canvas.hidden=true;document.body.append(canvas);
 const ctx=canvas.getContext('2d');
 let width=0,height=0,dpr=1,flakes=[],frame=0,last=0,elapsed=0,heroBox=null,mainBox=null;
 const rand=(a,b)=>a+Math.random()*(b-a);
 function measure(){const hero=document.querySelector('.hero');const box=hero?.getBoundingClientRect();heroBox=box&&box.width>0&&box.height>0?box:null;mainBox=document.querySelector('main')?.getBoundingClientRect()||null;}
 function makeFlake(first){return {x:rand(0,width),y:first?rand(0,height):rand(-45,-6),r:rand(1,2.7),speed:rand(13,35),drift:rand(4,12),phase:rand(0,6.28),alpha:rand(.3,.73)};}
 function resize(){width=window.innerWidth;height=window.innerHeight;dpr=Math.min(window.devicePixelRatio||1,1.5);canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);ctx?.setTransform(dpr,0,0,dpr,0,0);flakes=Array.from({length:width<=720?23:Math.min(52,Math.max(32,Math.round(width/30)))},()=>makeFlake(true));measure();}
 function stop(){if(frame)cancelAnimationFrame(frame);frame=0;last=0;canvas.hidden=true;ctx?.clearRect(0,0,width,height);}
 function tick(now){
  if(!enabled||reduced.matches||document.hidden||!ctx){stop();return;}
  frame=requestAnimationFrame(tick);if(!last){last=now;return;}if(now-last<33)return;
  const dt=Math.min(.075,(now-last)/1000);last=now;elapsed+=dt;
  ctx.clearRect(0,0,width,height);ctx.fillStyle='#e2f4ff';
  for(let i=0;i<flakes.length;i++){
   const f=flakes[i];f.y+=f.speed*dt;f.x+=Math.sin(elapsed*.7+f.phase)*f.drift*dt;
   if(f.y>height+8){flakes[i]=makeFlake(false);continue;}
   if(f.x>width+5)f.x=-4;if(f.x<-5)f.x=width+4;
   const inHero=heroBox&&f.y>=heroBox.top&&f.y<=heroBox.bottom&&f.x>=heroBox.left&&f.x<=heroBox.right;
   const outside=mainBox&&(f.x<mainBox.left+12||f.x>mainBox.right-12);
   // Keep snow visibly brighter on artwork and side gutters, faint on text and forms.
   ctx.globalAlpha=f.alpha*(inHero?.88:outside?.72:.24);
   ctx.beginPath();ctx.arc(f.x,f.y,f.r,0,Math.PI*2);ctx.fill();
  }
  ctx.globalAlpha=1;
 }
 function start(){if(!enabled||reduced.matches||document.hidden||!ctx){stop();return;}if(frame)return;resize();canvas.hidden=false;frame=requestAnimationFrame(tick);}
 function apply(){html.classList.toggle('mdkr-winter-on',enabled);button.setAttribute('aria-pressed',String(enabled));button.setAttribute('aria-label',enabled?'겨울 테마 끄기':'겨울 테마 켜기');button.title=enabled?'겨울 테마 ON · 클릭하여 끄기':'겨울 테마 OFF · 클릭하여 켜기';if(enabled)start();else stop();}
 button.addEventListener('click',()=>{enabled=!enabled;try{localStorage.setItem(key,enabled?'1':'0')}catch{}apply();});
 window.addEventListener('resize',()=>{if(frame)resize()},{passive:true});
 window.addEventListener('scroll',measure,{passive:true});
 window.addEventListener('hashchange',()=>requestAnimationFrame(measure));
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();else start()});
 if(reduced.addEventListener)reduced.addEventListener('change',apply);else reduced.addListener(apply);
 if(typeof ResizeObserver==='function'){const ro=new ResizeObserver(measure);const hero=document.querySelector('.hero');const main=document.querySelector('main');if(hero)ro.observe(hero);if(main)ro.observe(main);}
 apply();
})();
