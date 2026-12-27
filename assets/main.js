const tabs=document.querySelector('.tabs'), screenImage=document.querySelector('#screen');
tabs.hidden=false;
for (const button of tabs.children) {
  button.onclick=()=>{
    for(const b of tabs.children) b.setAttribute('aria-pressed',String(b===button));
    screenImage.src='assets/'+button.dataset.img+'.png';
    screenImage.alt=button.dataset.alt;
  };
}
const audio=document.querySelector('audio'), player=document.querySelector('.preview');
const track=player.querySelector('.track'), timer=player.querySelector('time');
const wave=player.querySelector('.wave');
for(let j=0;j<36;j++){
  const mark=document.createElement('i');
  mark.style.height=(4+Math.round(Math.abs(22*Math.sin(j*.42)*Math.cos(j*1.7))))+'px';
  wave.append(mark);
}
player.hidden=false;
function refresh(){
  player.classList.toggle('playing',!audio.paused);
  player.setAttribute('aria-label',audio.paused?'Play ensemble preview':'Pause ensemble preview');
  track.textContent=audio.paused?'Hear the band':'Pause preview';
  const pos=audio.ended?0:audio.currentTime;
  const length=audio.duration||17.5;
  timer.textContent='0:'+String(Math.ceil(length-pos)).padStart(2,'0');
  Array.from(wave.children).forEach((bar,i)=>bar.classList.toggle('lit',i<wave.children.length*pos/length));
}
for(const name of ['playing','pause','timeupdate','ended'])audio.addEventListener(name,refresh);
player.onclick=()=>audio.paused?audio.play().catch(()=>{track.textContent='Retry preview'}):audio.pause();
