function setupEntrance() {
  const cover = document.querySelector('.entrance');
  const homepage = document.querySelector('.homepage-content');
  const spacer = document.querySelector('.entrance-space');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  document.documentElement.classList.add('has-entrance');
  let pending = false;
  function paint() {
    pending = false;
    const progress = Math.min(1, Math.max(0, scrollY / spacer.offsetHeight));
    cover.hidden = progress >= 1;
    cover.style.opacity = Math.min(1, (1 - progress) / 0.36);
    cover.style.setProperty('--cutout-scale', motion.matches ? 1 : Math.pow(26, progress));
    homepage.style.transform = progress >= 1 ? '' : 'translateY(' + (scrollY - spacer.offsetHeight) + 'px)';
  }
  function schedule() {
    if (!pending) {
      pending = true;
      requestAnimationFrame(paint);
    }
  }
  paint();
  addEventListener('scroll', schedule, {passive:true});
  addEventListener('resize', schedule);
  addEventListener('pageshow', schedule);
  motion.addEventListener('change', schedule);
  document.addEventListener('focusin', event => {
    if (!cover.hidden && event.target.closest('a, button, summary, input, select')) {
      window.scrollTo({top: Math.max(scrollY, spacer.offsetHeight), behavior:'instant'});
      paint();
    }
  });
}
setupEntrance();

"use strict";

const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
const assembly = document.querySelector('#assembly');
const layers = [
  [document.querySelector('#rim-layer'), 0, -72],
  [document.querySelector('#shield-layer'), 0, 77],
  [document.querySelector('#sensor-layer'), 57, 65],
  [document.querySelector('#wire-layer'), 14, -63]
];
const labels = document.querySelector('#assembly-labels');
function updateAssembly() {
  const panel = assembly.getBoundingClientRect();
  const spacer = document.querySelector('.entrance-space');
  const layoutTop = panel.top + Math.max(0, scrollY - spacer.offsetHeight);
  const start = spacer.offsetHeight + Math.max(0, layoutTop - innerHeight * 0.64);
  const distance = Math.max(100, Math.min(layoutTop + panel.height * 0.3, innerHeight * 0.65));
  const progress = Math.max(0, Math.min(1, (scrollY - start) / distance));
  const spread = motionPreference.matches ? 1 : Math.sin(Math.PI * progress) ** 2;
  for (const [layer, x, y] of layers) {
    layer.setAttribute('transform', 'translate(' + x * spread + ' ' + y * spread + ')');
  }
  labels.setAttribute('opacity', Math.max(0, (spread - 0.45) / 0.55));
}
addEventListener('scroll', updateAssembly, {passive:true});
addEventListener('resize', updateAssembly);
motionPreference.addEventListener('change', updateAssembly);
updateAssembly();

const wave = document.querySelector("#wave");
const graph = wave.getContext("2d");
const menu = Array.from(document.querySelector("#menu").children);
const status = document.querySelector("#status");
let index = 0;
let graphFrame = 0;

function drawTrace(gesture, progress = 1) {
  const width = wave.width, height = wave.height;
  const left = 50, right = width - 24, top = 35, bottom = height - 52;
  graph.clearRect(0, 0, width, height);
  graph.font = "17px Segoe UI, sans-serif";
  graph.textBaseline = "middle";
  graph.fillStyle = "#445261";
  graph.fillText("Relative signal", left, 16);
  for (let row = 0; row <= 4; row++) {
    const y = top + (bottom - top) * row / 4;
    graph.beginPath();
    graph.moveTo(left, y);
    graph.lineTo(right, y);
    graph.strokeStyle = "#ccc1b0";
    graph.lineWidth = 1;
    graph.stroke();
  }
  for (let seconds = 0; seconds <= 4; seconds++) {
    const x = left + (right - left) * seconds / 4;
    graph.fillText(`${seconds} s`, Math.min(x - 8, right - 18), bottom + 24);
  }
  const pulses = gesture === "double" ? [1.13, 1.57] : gesture === "fast" ? [1, 1.29, 1.58, 1.87, 2.16, 2.45] : [];
  function trace(reference) {
    graph.beginPath();
    graph.lineWidth = 3;
    graph.strokeStyle = reference ? "#95613b" : "#315e7b";
    for (let sample = 0; sample <= 360 * progress; sample++) {
      const t = 4 * sample / 360;
      const x = left + (right - left) * sample / 360;
      const texture = Math.sin(t * 18) * 2 + Math.sin(t * 47) * 1.2;
      const pulse = pulses.reduce((total, center) => total + Math.exp(-((t - center) ** 2) / .005), 0);
      const y = (reference ? 230 : 116) + texture + pulse * (reference ? 4 : 94);
      if (sample) graph.lineTo(x, y);
      else graph.moveTo(x, y);
    }
    graph.stroke();
  }
  trace(false);
  trace(true);
}

function animateTrace(gesture) {
  cancelAnimationFrame(graphFrame);
  if (motionPreference.matches) {
    drawTrace(gesture);
    return;
  }
  const started = performance.now();
  function frame(time) {
    const progress = Math.min(1, (time - started) / 700);
    drawTrace(gesture, progress);
    if (progress < 1) graphFrame = requestAnimationFrame(frame);
  }
  graphFrame = requestAnimationFrame(frame);
}

let confirmed = false;

function applyGesture(gesture) {
  menu[index].removeAttribute("aria-current");
  if (gesture === "double") {
    index = confirmed ? 0 : (index + 1) % menu.length;
    confirmed = false;
    status.textContent = `${menu[index].textContent} is current. ${menu[(index + 1) % menu.length].textContent} is next.`;
  } else {
    status.textContent = `${menu[index].textContent} confirmed in the simulation. Double blink to return to HELP.`;
    confirmed = true;
  }
  menu[index].setAttribute("aria-current", "true");
  animateTrace(gesture);
}

document.querySelector("#double").addEventListener("click", () => applyGesture("double"));
document.querySelector("#fast").addEventListener("click", () => applyGesture("fast"));
drawTrace();
