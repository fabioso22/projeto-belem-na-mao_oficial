'use strict';

const cinematic = (() => {
  const container = document.getElementById('cinematic');
  const media = {
    docas: {src:'assets/videos/estacao-das-docas-loop.mp4', enabled:true},
    mosqueiro: {src:'assets/videos/mosqueiro-loop.mp4', enabled:false}
  };
  const layers = new Map();
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const reducedData = matchMedia('(prefers-reduced-data: reduce)');
  const connection = navigator.connection;
  let active;

  function allowed() {
    return !document.hidden && !motion.matches && !reducedData.matches &&
      !connection?.saveData && (navigator.deviceMemory ?? 4) > 2;
  }

  function getLayer(key) {
    if (layers.has(key)) return layers.get(key);
    const config = media[key];
    const layer = document.createElement('div');
    const video = document.createElement('video');
    layer.className = 'cinematic-layer';
    if (config.image) {
      layer.style.backgroundImage = 'url("' + config.image + '")';
      layer.classList.add('has-image');
    }
    video.autoplay = true;
    video.loop = true;
    video.defaultMuted = true;
    video.muted = true;
    video.playsInline = true;
    video.preload = 'none';
    layer.append(video);
    container.append(layer);
    const item = {layer, video, src:config.enabled ? config.src : undefined, failed:false};
    video.addEventListener('playing', () => {
      if (allowed() && (active === item || item.leaving)) layer.classList.add('has-video');
      else video.pause();
    });
    video.addEventListener('error', () => {
      item.failed = true;
      layer.classList.remove('has-video');
    });
    layers.set(key, item);
    return item;
  }

  function play(item) {
    if (!item?.src || item.failed || !allowed()) return;
    if (!item.video.getAttribute('src')) item.video.src = item.src;
    item.video.play().catch(() => {});
  }

  function fade(item, opacity, milliseconds, complete) {
    item.animation?.kill();
    if (window.gsap && milliseconds) {
      item.animation = gsap.to(item.layer, {
        opacity, duration:milliseconds / 1000, ease:'power2.inOut', overwrite:true,
        onComplete:complete
      });
    } else {
      item.layer.style.opacity = opacity;
      complete?.();
    }
  }

  function show(key, duration) {
    const config = Object.hasOwn(media, key) ? media[key] : undefined;
    const next = config && (config.enabled || config.image) ? getLayer(key) : undefined;
    if (next === active) return;
    const previous = active;
    active = next;
    const time = motion.matches ? 0 : duration;
    if (previous) {
      previous.leaving = true;
      fade(previous, 0, time, () => {
        previous.leaving = false;
        previous.video.pause();
      });
    }
    if (next) {
      next.leaving = false;
      fade(next, 1, time);
      play(next);
    }
  }

  function sync() {
    for (const item of layers.values()) {
      if (item === active && allowed()) play(item);
      else item.video.pause();
      if (!allowed()) item.layer.classList.remove('has-video');
    }
  }

  motion.addEventListener('change', sync);
  reducedData.addEventListener('change', sync);
  connection?.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  return {show};
})();

