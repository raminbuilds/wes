'use strict';

const tabs = document.querySelector('.tabs');
const screenshots = [...tabs.querySelectorAll('button')];
const image = document.querySelector('#screen');
const zoom = document.querySelector('.zoom');
const gallery = document.querySelector('dialog');
let current = 0;

function show(index) {
  current = (index + screenshots.length) % screenshots.length;
  const selected = screenshots[current];
  for (const tab of screenshots) tab.setAttribute('aria-pressed', String(tab === selected));
  image.src = zoom.href = 'assets/' + selected.dataset.img + '.png';
  image.alt = selected.dataset.alt;
  if (gallery.open) {
    const large = gallery.querySelector('img');
    large.src = image.src;
    large.alt = image.alt;
    gallery.querySelector('strong').textContent = selected.textContent;
  }
}
screenshots.forEach((button, i) => button.addEventListener('click', () => show(i)));
tabs.hidden = false;
function arrows(event) {
  if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
  event.preventDefault();
  show(current + (event.key === 'ArrowLeft' ? -1 : 1));
  if (!gallery.open) screenshots[current].focus({preventScroll: true});
}
document.querySelector('#inside').addEventListener('keydown', arrows);
if (typeof gallery.showModal === 'function') {
  document.querySelector('.bar span').hidden = false;
  zoom.addEventListener('click', event => {
    event.preventDefault();
    gallery.showModal();
    show(current);
  });
  gallery.querySelector('.prev').onclick = () => show(current - 1);
  gallery.querySelector('.next').onclick = () => show(current + 1);
  gallery.querySelector('.close').onclick = () => gallery.close();
  gallery.addEventListener('click', event => { if (event.target === gallery) gallery.close(); });
}
for (const panel of [zoom, gallery.querySelector('img')]) {
  let start;
  panel.addEventListener('touchstart', event => {
    start = event.touches.length === 1 ? event.touches[0] : null;
  }, {passive:true});
  panel.addEventListener('touchend', event => {
    if (!start || event.touches.length) return;
    const end = event.changedTouches[0];
    const dx = end.clientX - start.clientX;
    if (Math.abs(dx) > 42 && Math.abs(dx) > 1.5 * Math.abs(end.clientY - start.clientY)) {
      if (event.cancelable) event.preventDefault();
      show(current + (dx < 0 ? 1 : -1));
    }
    start = null;
  }, {passive:false});
}

const audio = document.querySelector('audio');
const player = document.querySelector('.player');
const play = player.querySelector('.transport');
const nameLabel = player.querySelector('.track');
const wave = player.querySelector('.wave');
const timer = player.querySelector('time');
const position = player.querySelector('input');
const statusLine = player.querySelector('.audio-status');
const feels = [...player.querySelectorAll('[data-audio]')];
let track;
let request = 0;
const clock = value => Math.floor(value / 60) + ':' + String(value % 60).padStart(2, '0');
function refresh() {
  const playing = !audio.paused && !audio.ended;
  document.querySelector('.listen').classList.toggle('playing', playing);
  play.setAttribute('aria-label', (playing ? 'Pause ' : 'Play ') + track.textContent + ' preview');
  nameLabel.textContent = playing ? 'Pause' : 'Hear the band';
  const duration = audio.duration || Number(track.dataset.duration);
  const seconds = audio.ended ? 0 : audio.currentTime;
  timer.textContent = clock(Math.ceil(Math.max(0,duration - seconds)));
  position.max = duration;
  position.value = seconds;
  position.setAttribute('aria-valuetext',clock(Math.floor(seconds))+' of '+clock(Math.ceil(duration)));
  Array.from(wave.children).forEach((bar,i) => bar.classList.toggle('lit', i < wave.children.length * seconds / duration));
}
async function start() {
  const id = ++request;
  statusLine.textContent = '';
  try { await audio.play(); }
  catch (error) {
    if (id === request && error.name !== 'AbortError') statusLine.textContent = 'Preview unavailable. Try playing it again.';
  }
  refresh();
}
function select(button) {
  const resume = !audio.paused;
  request++;
  audio.pause();
  track = button;
  statusLine.textContent = '';
  for (const feel of feels) feel.setAttribute('aria-pressed', String(feel === track));
  wave.replaceChildren(...track.dataset.wave.split(',').map(value => {
    const bar = document.createElement('i');
    bar.style.height = 3 + Number(value) + 'px';
    return bar;
  }));
  audio.src = track.dataset.audio;
  audio.preload = 'metadata';
  audio.load();
  refresh();
  if (resume) start();
}
for (const event of ['playing','pause','timeupdate','loadedmetadata','ended','seeked']) audio.addEventListener(event,refresh);
play.onclick = () => audio.paused ? start() : audio.pause();
position.oninput = () => { audio.currentTime = Number(position.value); refresh(); };
for (const feel of feels) feel.onclick = () => { if (feel !== track) select(feel); };
select(feels[0]);
player.hidden = false;

for (const button of document.querySelectorAll('.copy')) {
  button.hidden = false;
  let reset;
  button.onclick = async () => {
    const code = button.previousElementSibling;
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = 'Copied ✓';
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(code);
      button.textContent = 'Selected · copy manually';
    }
    clearTimeout(reset);
    reset = setTimeout(() => { button.textContent = 'Copy checksum'; }, 3000);
  };
}
