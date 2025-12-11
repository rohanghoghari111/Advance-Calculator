const canvas = document.getElementById("fireworks");
const ctx = canvas.getContext("2d");

canvas.width = window.innerWidth;
canvas.height = window.innerHeight;

let fireworks = [];
const gravity = 0.05;
const friction = 0.98;

// Random helper
function random(min, max) {
  return Math.random() * (max - min) + min;
}

// Particle class
class Particle {
  constructor(x, y, hue) {
    this.x = x;
    this.y = y;
    this.hue = hue;
    this.radius = random(2, 4);
    this.angle = random(0, Math.PI * 2);
    this.speed = random(2, 7);
    this.alpha = 1;
    this.decay = random(0.015, 0.03);
    this.trail = [];
  }

  update() {
    this.trail.push({ x: this.x, y: this.y });
    if (this.trail.length > 5) this.trail.shift();

    this.speed *= friction;
    this.x += Math.cos(this.angle) * this.speed;
    this.y += Math.sin(this.angle) * this.speed + gravity;
    this.alpha -= this.decay;
  }

  draw() {
    ctx.beginPath();
    for (let i = 0; i < this.trail.length; i++) {
      const p = this.trail[i];
      ctx.globalAlpha = (i + 1) / this.trail.length * this.alpha;
      ctx.fillStyle = `hsl(${this.hue}, 100%, 60%)`;
      ctx.arc(p.x, p.y, this.radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
    }
    ctx.globalAlpha = 1;
  }
}

// Firework class
class Firework {
  constructor(x, y) {
    const count = random(50, 100);
    const baseHue = random(0, 360);

    this.particles = [];

    for (let i = 0; i < count; i++) {
      const hue = (baseHue + i * (360 / count)) % 360;
      this.particles.push(new Particle(x, y, hue));
    }
  }

  update() {
    this.particles.forEach((p) => p.update());
    this.particles = this.particles.filter((p) => p.alpha > 0);
  }

  draw() {
    this.particles.forEach((p) => p.draw());
  }

  isDone() {
    return this.particles.length === 0;
  }
}

// Animation Loop
function animate() {
  ctx.fillStyle = "rgba(0,0,0,0.15)";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  fireworks.forEach((fw) => {
    fw.update();
    fw.draw();
  });

  fireworks = fireworks.filter((fw) => !fw.isDone());

  requestAnimationFrame(animate);
}

// Auto firework every 1.2 sec
setInterval(() => {
  fireworks.push(
    new Firework(random(100, canvas.width - 100), random(50, canvas.height / 2))
  );
}, 1200);

// Click burst
canvas.addEventListener("click", (e) => {
  fireworks.push(new Firework(e.clientX, e.clientY));
});

// Mouse move mini sparks
canvas.addEventListener("mousemove", (e) => {
  if (Math.random() < 0.05) {
    fireworks.push(new Firework(e.clientX, e.clientY));
  }
});

// Resize auto fix
window.addEventListener("resize", () => {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
});

animate();
