'use strict';

const $ = id => document.getElementById(id);
const stage = $('stage');
const screen = $('screen');
const menu = $('menu');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const slideIndex = Object.fromEntries(slides.map((slide, index) => [slide.id, index]));
const featureIds = new Set(features.map(feature => feature.id));
let current = 0;
let step = 0;
let branch = false;
let busy = false;
let notesWindow;
let noticeTimeout;
let journeyView;
let mosqueiroView;
let storyEffect;

function fit() {
  const {clientWidth, clientHeight} = document.documentElement;
  stage.style.setProperty('--scale', Math.min(clientWidth / 1600, clientHeight / 900));
}

function updateNotes() {
  if (!notesWindow || notesWindow.closed) return;
  const doc = notesWindow.document;
  const slide = slides[current];
  const labels = slide.stepLabels || (slide.id === 'viagem' ? journey.labels : null);
  const notes = slide.stepNotes || (slide.id === 'viagem' ? journey.notes : null);
  const nextLabel = step < (slide.steps || 0)
    ? (labels?.[step + 1] || 'Revelar etapa ' + (step + 1))
    : (slides[current + 1]?.label || 'Fim da apresentação');
  doc.getElementById('note-title').textContent = labels?.[step] || slide.label;
  doc.getElementById('note-body').textContent = notes?.[step] || slide.note;
  doc.getElementById('note-next').textContent = nextLabel;
  doc.getElementById('note-progress').textContent = $('count').textContent;
}

function refresh() {
  const slide = slides[current];
  const steps = slide.steps || 0;
  if (slide.id === 'viagem') journeyView?.show(step);
  if (slide.id === closing.slide.id) storyEffect?.show(step);
  $('chapter').textContent = slide.chapter;
  $('count').textContent = String(current + 1).padStart(2, '0') + ' / ' + slides.length
    + (steps ? ' · etapa ' + (step + 1) + '/' + (steps + 1) : '');
  const progress = (current - (slide.id === closing.slide.id ? 1 : 0) + (steps ? step / steps : 0)) / (slides.length - 1);
  const progressBar = $('progress');
  progressBar.style.setProperty('--progress', Math.min(1, progress));
  progressBar.setAttribute('aria-valuenow', Math.round(progress * 100));
  $('prev').disabled = current === 0 && step === 0;
  $('next').disabled = current === slides.length - 1 && step === steps;
  for (const item of screen.querySelectorAll('[data-step]')) {
    const visible = step >= Number(item.dataset.step);
    const newlyVisible = visible && !item.classList.contains('revealed');
    item.classList.toggle('revealed', visible);
    item.setAttribute('aria-hidden', String(!visible));
    item.inert = !visible;
    if (newlyVisible && item.matches('.story-metric')) narrative.animateNumber(item);
    const number = newlyVisible && item.closest('.stats') && item.querySelector('strong');
    if (number && window.gsap && !reducedMotion.matches) {
      gsap.fromTo(number,{clipPath:'inset(0 100% 0 0)',y:8},{
        clipPath:'inset(0 -5% 0 0)',y:0,duration:.48,ease:'power2.out',clearProps:'clipPath,transform'
      });
    }
  }
  for (const button of $('sections').querySelectorAll('button')) {
    button.setAttribute('aria-current', String(Number(button.dataset.index) === current));
  }
  updateNotes();
}

function render(direction = 1) {
  const slide = slides[current];
  screen.innerHTML = '<section class="scene" data-scene="' + slide.id + '" aria-label="' + slide.label + '" tabindex="-1">' + slide.html + '</section>';
  if (slide.id === 'abertura2') mosqueiroView = mosqueiro.mount(screen.firstElementChild);
  if (slide.id === 'cidade') storyEffect = cityModel.mount(screen.querySelector('.city-stage'),screen.querySelectorAll('.city-callout'));
  if (slide.id === 'equipe-completa') storyEffect = aurora.mount(screen.querySelector('.team-aurora .opening-aurora'),{maxWidth:560});
  if (slide.id === closing.slide.id) storyEffect = closing.mount(screen.querySelector('.closing'));
  if (slide.id !== 'nossa-solucao') narrative.animate(screen.firstElementChild);
  if (slide.id === 'viagem') journeyView = journey.mount(screen.firstElementChild);
  const cards = screen.querySelectorAll('.feature .icon img');
  if (cards.length && window.gsap && !reducedMotion.matches) {
    gsap.fromTo(cards,{opacity:0,y:13,scale:.87},{
      opacity:1,y:0,scale:1,stagger:.045,duration:.46,ease:'power2.out',clearProps:'opacity,transform'
    });
  }
  screen.style.setProperty('--direction', direction);
  refresh();
}

function sharedIcon(previous, next) {
  if (previous === 'funcionalidades' && featureIds.has(next)) return next;
  if (next === 'funcionalidades' && featureIds.has(previous)) return previous;
  return '';
}

function move(index, options = {}) {
  if (busy || index < 0 || index >= slides.length || index === current) return;
  const previous = slides[current].id;
  const next = slides[index].id;
  const fromMosqueiro = previous === 'abertura2' && next === 'viagem';
  const productChange = (previous==='problema' && next==='nossa-solucao') ||
    (previous==='nossa-solucao' && next==='problema');
  const chapterChange = slides[current].chapter !== slides[index].chapter;
  const flight = sharedIcon(previous, next);
  const source = flight && screen.querySelector('[data-flight="' + flight + '"]');
  const direction = Math.sign(index - current);
  const oldScene = screen.firstElementChild;
  narrative.stop(oldScene);
  const bridge = productChange && window.gsap && !reducedMotion.matches ? narrative.captureBridge(oldScene) : [];
  const oldStory = storyEffect;
  if (oldStory) {oldStory.pause();storyEffect=undefined;}
  if (previous === 'abertura2') {
    mosqueiroView?.pause();
    mosqueiroView = undefined;
  }
  const oldJourney = previous === 'viagem' ? journeyView : null;
  oldJourney?.pause();
  const restoreFocus = oldScene.contains(document.activeElement);
  const from = source && !reducedMotion.matches ? source.getBoundingClientRect() : null;

  current = index;
  step = options.lastStep ? (slides[index].steps || 0) : 0;
  branch = previous === 'funcionalidades' && featureIds.has(next) && Boolean(options.branch);
  render(direction);
  cinematic.show(slides[current].background, from ? 700 : 590);
  const newScene = screen.firstElementChild;
  if (next === 'nossa-solucao') {
    narrative.animate(newScene,previous);
  }
  if (restoreFocus) newScene.focus({preventScroll: true});
  if (reducedMotion.matches || next === 'abertura2') {
    oldJourney?.dispose();
    oldStory?.dispose();
    return;
  }

  busy = true;
  const duration = from ? 700 : fromMosqueiro ? 580 : productChange ? 760 : chapterChange ? 590 : 410;
  const easing = 'cubic-bezier(.2,.72,.2,1)';
  oldScene.classList.add('outgoing');
  oldScene.inert = true;
  oldScene.setAttribute('aria-hidden', 'true');
  screen.prepend(oldScene);
  const exitScale = chapterChange && !from ? 1 + .035 * direction : .985;
  if (!fromMosqueiro) {
    oldScene.animate([
      {opacity:1},
      {opacity:0,transform:'translateX(' + (-direction * 32) + 'px) scale(' + exitScale + ')'}
    ], {duration:duration * .72,easing,fill:'forwards'});
  }
  const initialTransform = from || fromMosqueiro || productChange ? 'none' : 'translateX(' + (direction * 38)
    + 'px) scale(' + (chapterChange ? 1 - .05 * direction : 1) + ')';
  const entry = fromMosqueiro && window.gsap
    ? gsap.timeline({defaults:{duration:.58,ease:'sine.inOut'}})
        .to(oldScene.querySelector('.mosqueiro-curtain-top'),{yPercent:-102},0)
        .to(oldScene.querySelector('.mosqueiro-curtain-bottom'),{yPercent:102},0)
        .fromTo(newScene,{opacity:0},{opacity:1,clearProps:'opacity'},.045).then()
    : window.gsap
    ? gsap.fromTo(newScene, {opacity:0, transform:initialTransform}, {
        opacity:1, transform:'none', duration:duration / 1000, ease:'power2.out',
        clearProps:'opacity,transform'
      }).then()
    : newScene.animate([
        {opacity:0,transform:initialTransform},
        {opacity:1,transform:'none'}
      ], {duration,easing}).finished;
  let sweep;
  if (bridge.length) oldScene.classList.add('has-product-bridge');
  const cleanBridge = bridge.length ? narrative.playBridge(bridge,newScene,stage,next==='problema') : null;
  if (chapterChange && !from && !fromMosqueiro) {
    sweep = document.createElement('div');
    sweep.className = 'chapter-sweep';
    sweep.setAttribute('aria-hidden', 'true');
    stage.append(sweep);
    sweep.animate([
      {opacity:0,transform:'translateX(' + (-direction * 100) + '%)'},
      {opacity:.8,offset:.48},
      {opacity:0,transform:'translateX(' + (direction * 100) + '%)'}
    ], {duration,easing,fill:'forwards'});
  }
  let clone;
  let target;
  if (from) {
    target = newScene.querySelector('[data-flight="' + flight + '"]');
    const to = target.getBoundingClientRect();
    const bounds = stage.getBoundingClientRect();
    const scale = bounds.width / stage.offsetWidth;
    clone = source.cloneNode(true);
    clone.setAttribute('aria-hidden', 'true');
    Object.assign(clone.style, {
      position:'absolute', zIndex:8, pointerEvents:'none',
      left:(from.left - bounds.left) / scale + 'px',
      top:(from.top - bounds.top) / scale + 'px',
      width:from.width / scale + 'px', height:from.height / scale + 'px',
      transformOrigin:'top left'
    });
    clone.classList.add('flight');
    target.style.visibility = 'hidden';
    source.style.visibility = 'hidden';
    stage.append(clone);
    const dx = (to.left - from.left) / scale;
    const dy = (to.top - from.top) / scale;
    const scaleTo = to.width / from.width;
    if (window.gsap) {
      gsap.to(clone,{x:dx,y:dy,scale:scaleTo,duration:duration / 1000,ease:'power3.inOut'});
    } else {
      clone.animate([{transform:'none'},{transform:'translate(' + dx + 'px,' + dy + 'px) scale(' + scaleTo + ')'}], {duration,easing,fill:'forwards'});
    }
  }
  entry.finally(() => {
    oldJourney?.dispose();
    oldStory?.dispose();
    cleanBridge?.();
    oldScene.remove();
    clone?.remove();
    sweep?.remove();
    if (target) target.style.visibility = '';
    busy = false;
  }).catch(() => {});
}

function advance() {
  if (busy) return;
  if (step < (slides[current].steps || 0)) {
    step += 1;
    refresh();
  } else {
    move(current + 1);
  }
}

function back() {
  if (busy) return;
  if (step > 0) {
    step -= 1;
    refresh();
  } else {
    move(branch ? slideIndex.funcionalidades : current - 1, {lastStep:true});
  }
}

function tell(message) {
  $('notice').textContent = message;
  clearTimeout(noticeTimeout);
  noticeTimeout = setTimeout(() => { $('notice').textContent = ''; }, 3500);
}

async function fullscreen() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    tell('Tela cheia indisponível. Tente F11 no navegador.');
  }
}

function openNotes() {
  if (notesWindow && !notesWindow.closed) {
    notesWindow.focus();
    return;
  }
  notesWindow = window.open('', 'belem-na-mao-notas', 'popup,width=650,height=475');
  if (!notesWindow) {
    tell('Permita a abertura de janelas para visualizar as notas.');
    return;
  }
  const doc = notesWindow.document;
  doc.open();
  doc.write(`<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Notas · BelémNaMão</title><style>
    body{margin:0;padding:32px;background:#101827;color:#f5f7ff;font:18px/1.5 system-ui}
    h1{font-size:36px;line-height:1.1;margin:16px 0}small{color:#ff8357}button{font:inherit;padding:8px 16px;background:#202f49;color:white;border:1px solid #485f81;border-radius:8px;cursor:pointer}
    </style><main><small id="note-progress"></small><h1 id="note-title"></h1><p id="note-body"></p><p>Próximo comando: <strong id="note-next"></strong></p>
    <button id="note-prev">Voltar</button> <button id="note-forward">Avançar</button></main></html>`);
  doc.close();
  doc.getElementById('note-prev').onclick = back;
  doc.getElementById('note-forward').onclick = advance;
  doc.addEventListener('keydown', event => {
    if (event.target.closest('button') && event.code === 'Space') return;
    if (navigationKey(event)) event.preventDefault();
  });
  updateNotes();
}

function navigationKey(event) {
  if (['ArrowRight', 'ArrowDown', 'PageDown'].includes(event.key) || event.code === 'Space') {
    if (!event.repeat) advance();
  } else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(event.key)) {
    if (!event.repeat) back();
  } else return false;
  return true;
}

$('sections').innerHTML = slides.map((slide, index) =>
  '<button data-index="' + index + '"><small>' + String(index + 1).padStart(2, '0') + ' · ' + slide.chapter + '</small><strong>' + slide.label + '</strong></button>').join('');
$('sections').onclick = event => {
  const item = event.target.closest('[data-index]');
  if (!item) return;
  menu.close();
  move(Number(item.dataset.index));
  screen.firstElementChild.focus({preventScroll:true});
};
$('overview').onclick = () => { if (!busy) menu.showModal(); };
$('close').onclick = () => menu.close();
$('home').onclick = () => move(0);
$('notes').onclick = openNotes;
$('full').onclick = fullscreen;
$('next').onclick = advance;
$('prev').onclick = back;
screen.onclick = event => {
  if (busy) return;
  if (event.target.closest('[data-opening-start]')) {
    advance();
    return;
  }
  const control = event.target.closest('[data-go]');
  if (control) move(slideIndex[control.dataset.go], {branch:true});
  const tab = event.target.closest('[data-picture]');
  if (!tab || busy || tab.getAttribute('aria-pressed') === 'true') return;
  const gallery = tab.closest('.capture');
  for (const button of gallery.querySelectorAll('[data-picture]')) {
    button.setAttribute('aria-pressed', String(button === tab));
  }
  for (const image of gallery.querySelectorAll('[data-capture]')) {
    image.hidden = image.dataset.capture !== tab.dataset.picture;
  }
};
document.addEventListener('keydown', event => {
  if (menu.open || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.target.closest('button') && event.code === 'Space') return;
  if (navigationKey(event)) event.preventDefault();
  else if (!event.repeat) {
    const key = event.key.toLowerCase();
    if (key === 'f') fullscreen();
    if (key === 'n') openNotes();
    if (key === 'o' && !busy) menu.showModal();
    if (key === 'escape' && document.fullscreenElement) document.exitFullscreen().catch(() => {});
  }
});
document.addEventListener('fullscreenchange', () => {
  $('full').textContent = document.fullscreenElement ? 'Sair da tela cheia' : 'Tela cheia';
  fit();
});
addEventListener('resize', fit);
addEventListener('pagehide', () => notesWindow?.close());
fit();
render();
cinematic.show(slides[current].background, 0);

