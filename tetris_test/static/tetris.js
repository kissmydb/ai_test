const COLS = 10;
const ROWS = 20;
const BLOCK = 30;
const COLORS = ["#22d3ee", "#fb7185", "#fbbf24", "#a78bfa", "#4ade80", "#f97316", "#38bdf8"];

const SHAPES = [
  [[1, 1, 1, 1]],
  [[1, 1], [1, 1]],
  [[0, 1, 0], [1, 1, 1]],
  [[1, 0, 0], [1, 1, 1]],
  [[0, 0, 1], [1, 1, 1]],
  [[0, 1, 1], [1, 1, 0]],
  [[1, 1, 0], [0, 1, 1]],
];

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const scoreEl = document.getElementById("score");
const userEl = document.getElementById("username");
const startBtn = document.getElementById("startBtn");
const boardEl = document.getElementById("leaderboard");

let grid = [];
let piece = null;
let username = "";
let score = 0;
let timer = null;
let playing = false;

function resetGrid() {
  grid = Array.from({ length: ROWS }, () => Array(COLS).fill(0));
}

function randomPiece() {
  const idx = Math.floor(Math.random() * SHAPES.length);
  return {
    x: 3,
    y: 0,
    shape: SHAPES[idx],
    color: idx + 1,
  };
}

function rotate(shape) {
  return shape[0].map((_, i) => shape.map((row) => row[i]).reverse());
}

function collides(nx, ny, shape) {
  for (let y = 0; y < shape.length; y += 1) {
    for (let x = 0; x < shape[y].length; x += 1) {
      if (!shape[y][x]) continue;
      const px = nx + x;
      const py = ny + y;
      if (px < 0 || px >= COLS || py >= ROWS) return true;
      if (py >= 0 && grid[py][px]) return true;
    }
  }
  return false;
}

function mergePiece() {
  piece.shape.forEach((row, y) => {
    row.forEach((v, x) => {
      if (v && piece.y + y >= 0) {
        grid[piece.y + y][piece.x + x] = piece.color;
      }
    });
  });
}

function clearLines() {
  let cleared = 0;
  for (let y = ROWS - 1; y >= 0; y -= 1) {
    if (grid[y].every((cell) => cell > 0)) {
      grid.splice(y, 1);
      grid.unshift(Array(COLS).fill(0));
      cleared += 1;
      y += 1;
    }
  }
  if (cleared > 0) {
    score += cleared;
    scoreEl.textContent = String(score);
  }
}

async function postScore() {
  try {
    await fetch("/api/scores", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, score }),
    });
  } catch (err) {
    console.error(err);
  }
  await loadLeaderboard();
}

function spawnPiece() {
  piece = randomPiece();
  if (collides(piece.x, piece.y, piece.shape)) {
    playing = false;
    clearInterval(timer);
    postScore();
    alert(`游戏结束，${username} 得分：${score}`);
  }
}

function drawCell(x, y, val) {
  ctx.fillStyle = val ? COLORS[val - 1] : "#020617";
  ctx.fillRect(x * BLOCK, y * BLOCK, BLOCK - 1, BLOCK - 1);
}

function draw() {
  for (let y = 0; y < ROWS; y += 1) {
    for (let x = 0; x < COLS; x += 1) {
      drawCell(x, y, grid[y][x]);
    }
  }
  if (piece) {
    piece.shape.forEach((row, y) => {
      row.forEach((v, x) => {
        if (v) drawCell(piece.x + x, piece.y + y, piece.color);
      });
    });
  }
}

function tick() {
  if (!piece) return;
  if (!collides(piece.x, piece.y + 1, piece.shape)) {
    piece.y += 1;
  } else {
    mergePiece();
    clearLines();
    spawnPiece();
  }
  draw();
}

function startGame() {
  // Prevent accidental restarts caused by keyboard activation on focused button.
  if (playing) return;

  const name = userEl.value.trim();
  if (!name) {
    alert("请先输入用户名");
    return;
  }
  username = name;
  score = 0;
  scoreEl.textContent = "0";
  resetGrid();
  spawnPiece();
  draw();
  playing = true;
  startBtn.blur();
  clearInterval(timer);
  timer = setInterval(tick, 500);
}

function move(dx) {
  if (!playing || !piece) return;
  if (!collides(piece.x + dx, piece.y, piece.shape)) {
    piece.x += dx;
    draw();
  }
}

function drop() {
  if (!playing || !piece) return;
  if (!collides(piece.x, piece.y + 1, piece.shape)) {
    piece.y += 1;
  }
  draw();
}

function rotatePiece() {
  if (!playing || !piece) return;
  const rotated = rotate(piece.shape);
  if (!collides(piece.x, piece.y, rotated)) {
    piece.shape = rotated;
    draw();
  }
}

async function loadLeaderboard() {
  try {
    const resp = await fetch("/api/leaderboard");
    const data = await resp.json();
    boardEl.innerHTML = "";
    data.leaderboard.forEach((it) => {
      const li = document.createElement("li");
      li.innerHTML = `<span>${it.username}</span><strong>${it.score}</strong>`;
      boardEl.appendChild(li);
    });
  } catch (err) {
    console.error(err);
  }
}

document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft") move(-1);
  else if (e.key === "ArrowRight") move(1);
  else if (e.key === "ArrowDown") drop();
  else if (e.key === "ArrowUp") rotatePiece();
});

startBtn.addEventListener("click", startGame);
loadLeaderboard();
setInterval(loadLeaderboard, 5000);
