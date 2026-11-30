"use strict";

const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
const glasses = document.querySelector("#glasses");
const scene = glasses.getContext("2d");
const motionButton = document.querySelector("#motion");
let rotating = !motionPreference.matches;
let animationFrame = 0;
let elapsed = 0;
let previousTime = 0;

function lens(side, depth) {
  return Array.from({ length: 49 }, (_, index) => {
    const angle = index * Math.PI / 24;
    const x = Math.cos(angle);
    const y = Math.sin(angle);
    return [side * 111 + 91 * Math.sign(x) * Math.abs(x) ** .76,
      57 * Math.sign(y) * Math.abs(y) ** .79, depth];
  });
}

const lenses = [-1, 1].map(side => ({ side, rim: lens(side, 0), rear: lens(side, 13) }));

function drawGlasses(time) {
  const yaw = -.28 + .33 * Math.sin(time / 2200);
  const pitch = -.19 + .075 * Math.cos(time / 2700);
  const project = ([x, y, z]) => {
    const horizontal = Math.cos(yaw) * x + Math.sin(yaw) * z;
    const depth = Math.cos(yaw) * z - Math.sin(yaw) * x;
    const vertical = Math.cos(pitch) * y - Math.sin(pitch) * depth;
    const scale = 590 / (590 + Math.cos(pitch) * depth + Math.sin(pitch) * y);
    return [400 + horizontal * scale, 277 + vertical * scale];
  };
  function path(points) {
    scene.beginPath();
    points.forEach((point, index) => {
      const [x, y] = project(point);
      if (index) scene.lineTo(x, y);
      else scene.moveTo(x, y);
    });
  }
  function stroke(points, color, width) {
    path(points);
    scene.strokeStyle = color;
    scene.lineWidth = width;
    scene.stroke();
  }

  scene.clearRect(0, 0, 800, 560);
  scene.lineJoin = "round";
  scene.lineCap = "round";
  scene.setLineDash([2, 8]);
  for (const [horizontal, vertical] of [[326, 159], [278, 118]]) {
    scene.beginPath();
    scene.ellipse(400, 276, horizontal, vertical, -.23, 0, Math.PI * 2);
    scene.strokeStyle = "#c6ae7b80";
    scene.lineWidth = 1;
    scene.stroke();
  }
  scene.setLineDash([]);
  const orbit = time / 2900;
  scene.fillStyle = "#dbc398";
  scene.beginPath();
  scene.arc(400 + 298 * Math.cos(orbit), 275 + 145 * Math.sin(orbit), 4, 0, Math.PI * 2);
  scene.fill();
  const shadow = scene.createRadialGradient(400, 392, 3, 400, 392, 210);
  shadow.addColorStop(0, "#10192299");
  shadow.addColorStop(1, "#10192200");
  scene.save();
  scene.translate(0, 304);
  scene.scale(1, .23);
  scene.fillStyle = shadow;
  scene.fillRect(150, 180, 500, 425);
  scene.restore();
  for (const { side } of lenses) {
    const arm = [[side * 201, -21, 4], [side * 216, -26, 31],
      [side * 209, -24, 132], [side * 197, -11, 198], [side * 183, 10, 233]];
    stroke(arm, "#111820", 18);
    stroke(arm, "#8d7754", 3);
  }
  for (const { side, rim, rear } of lenses) {
    stroke(rear, "#111b25", 12);
    path(rim);
    const glass = scene.createLinearGradient(250, 190, 500, 368);
    glass.addColorStop(0, "#ebeedb66");
    glass.addColorStop(.45, "#a9bdc33a");
    glass.addColorStop(1, "#b49e7220");
    scene.fillStyle = glass;
    scene.fill();
    stroke(rim, "#151f29", 11);
    stroke(rim, "#b59b6e", 2.3);
    stroke([[side * 165, -35, -2], [side * 123, -48, -2], [side * 81, -43, -2]], "#f1e2bd72", 2);
  }
  const bridge = [[-20, -13, 0], [-10, -23, -3], [0, -26, -5], [10, -23, -3], [20, -13, 0]];
  stroke(bridge, "#141d27", 12);
  stroke(bridge, "#bd9b61", 2);
  for (const x of [-194, 194]) {
    const [left, top] = project([x, -28, -6]);
    scene.fillStyle = "#232831";
    scene.fillRect(left - 9, top - 7, 18, 14);
    scene.strokeStyle = "#d0ac72";
    scene.lineWidth = 1;
    scene.strokeRect(left - 9, top - 7, 18, 14);
    scene.fillStyle = "#e7cc92";
    scene.fillRect(left - 3, top - 2, 6, 4);
  }
}

function animate(time) {
  if (previousTime) elapsed += Math.min(time - previousTime, 50);
  previousTime = time;
  drawGlasses(elapsed);
  if (rotating) animationFrame = requestAnimationFrame(animate);
}

function setRotation(value) {
  rotating = value;
  motionButton.textContent = value ? "Pause rotation" : "Play rotation";
  cancelAnimationFrame(animationFrame);
  previousTime = 0;
  if (value) animationFrame = requestAnimationFrame(animate);
  else drawGlasses(elapsed);
}

motionButton.addEventListener("click", () => setRotation(!rotating));
motionPreference.addEventListener("change", event => setRotation(!event.matches));
setRotation(rotating);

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

/* The counter of the headline's o becomes the entrance to the prototype. */
document.getElementById("enter-prototype").addEventListener("click", async event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey ||
      matchMedia("(prefers-reduced-motion: reduce)").matches || !Element.prototype.animate) return;
  event.preventDefault();
  if (document.querySelector(".portal-copy")) return;
  const letter = document.getElementById("portal-letter");
  const box = letter.getBoundingClientRect();
  const style = getComputedStyle(letter);
  const copy = document.createElement("span");
  copy.className = "portal-copy";
  copy.textContent = letter.textContent;
  copy.setAttribute("aria-hidden", "true");
  Object.assign(copy.style, {position:"fixed", left:box.left+"px", top:box.top+"px",
    width:box.width+"px", height:box.height+"px", display:"grid", placeItems:"center",
    font:style.font, color:style.color, background:"#f3eee4", zIndex:1000, pointerEvents:"none"});
  document.body.append(copy);
  try {
    await copy.animate([{transform:"scale(1)"},{transform:"scale(140)"}],
      {duration:820,easing:"cubic-bezier(.55,.02,.9,.45)",fill:"forwards"}).finished;
    location.hash = "prototype";
    const section = document.getElementById("prototype");
    section.tabIndex = -1;
    section.focus({preventScroll:true});
    section.scrollIntoView({behavior:"instant"});
    await copy.animate([{opacity:1},{opacity:0}],{duration:200,fill:"forwards"}).finished;
  } finally { copy.remove(); }
});
