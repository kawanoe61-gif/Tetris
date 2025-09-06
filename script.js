// 簡易テトリス (HTML5 Canvas)
// 10x20 グリッド、基本ルール/回転/ライン消去/スコア/レベル対応

const COLS = 10;
const ROWS = 20;
const BLOCK = 30; // 1マスのピクセル

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d');
const nextCanvas = document.getElementById('next');
const nextCtx = nextCanvas.getContext('2d');

const scoreEl = document.getElementById('score');
const levelEl = document.getElementById('level');
const linesEl = document.getElementById('lines');

const btnStart = document.getElementById('btn-start');
const btnPause = document.getElementById('btn-pause');

// ピース定義（S, Z, L, J, I, O, T）
const SHAPES = {
  I: [
    [0,0,0,0],
    [1,1,1,1],
    [0,0,0,0],
    [0,0,0,0],
  ],
  J: [
    [1,0,0],
    [1,1,1],
    [0,0,0],
  ],
  L: [
    [0,0,1],
    [1,1,1],
    [0,0,0],
  ],
  O: [
    [1,1],
    [1,1],
  ],
  S: [
    [0,1,1],
    [1,1,0],
    [0,0,0],
  ],
  Z: [
    [1,1,0],
    [0,1,1],
    [0,0,0],
  ],
  T: [
    [0,1,0],
    [1,1,1],
    [0,0,0],
  ],
};

const COLORS = {
  I: '#5AD6FF',
  J: '#6AA6FF',
  L: '#FFA759',
  O: '#FFD85A',
  S: '#49E68E',
  Z: '#FF6B6B',
  T: '#C18CFF',
};

function rotate(matrix) {
  // 右回転 (転置 + 反転)
  const N = matrix.length;
  const res = Array.from({ length: N }, () => Array(N).fill(0));
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      res[x][N - 1 - y] = matrix[y][x];
    }
  }
  return res;
}

function createMatrix(w, h) {
  return Array.from({ length: h }, () => Array(w).fill(0));
}

class Piece {
  constructor(type) {
    this.type = type;
    this.matrix = SHAPES[type].map(row => row.slice());
    this.color = COLORS[type];
    this.x = Math.floor((COLS - this.matrix[0].length) / 2);
    this.y = 0;
  }
}

class Game {
  constructor() {
    this.board = createMatrix(COLS, ROWS); // 0 は空、文字は色参照
    this.score = 0;
    this.level = 1;
    this.lines = 0;

    this.dropInterval = 1000; // ms
    this.dropCounter = 0;
    this.lastTime = 0;
    this.paused = false;
    this.gameOver = false;

    this.bag = [];
    this.current = null;
    this.next = null;
  }

  reset() {
    this.board = createMatrix(COLS, ROWS);
    this.score = 0;
    this.level = 1;
    this.lines = 0;
    this.dropInterval = 1000;
    this.dropCounter = 0;
    this.lastTime = 0;
    this.paused = false;
    this.gameOver = false;

    this.bag = [];
    this.current = null;
    this.next = null;

    this.spawn();
    this.updatePanel();
  }

  updatePanel() {
    scoreEl.textContent = this.score;
    levelEl.textContent = this.level;
    linesEl.textContent = this.lines;
  }

  getFromBag() {
    if (this.bag.length === 0) {
      this.bag = Object.keys(SHAPES);
      // フィッシャー–イェーツでシャッフル
      for (let i = this.bag.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [this.bag[i], this.bag[j]] = [this.bag[j], this.bag[i]];
      }
    }
    return this.bag.pop();
  }

  spawn() {
    if (!this.next) {
      this.next = new Piece(this.getFromBag());
    }
    this.current = this.next;
    this.current.x = Math.floor((COLS - this.current.matrix[0].length) / 2);
    this.current.y = 0;
    this.next = new Piece(this.getFromBag());

    if (this.collide()) {
      this.gameOver = true;
      this.paused = true;
    }
  }

  collide(offsetX = 0, offsetY = 0, mat = this.current.matrix) {
    const m = mat;
    const o = { x: this.current.x + offsetX, y: this.current.y + offsetY };
    for (let y = 0; y < m.length; y++) {
      for (let x = 0; x < m[y].length; x++) {
        if (m[y][x]) {
          const by = y + o.y;
          const bx = x + o.x;
          if (bx < 0 || bx >= COLS || by >= ROWS) return true;
          if (by >= 0 && this.board[by][bx]) return true;
        }
      }
    }
    return false;
  }

  merge() {
    const m = this.current.matrix;
    for (let y = 0; y < m.length; y++) {
      for (let x = 0; x < m[y].length; x++) {
        if (m[y][x]) {
          const by = y + this.current.y;
          const bx = x + this.current.x;
          if (by >= 0) this.board[by][bx] = this.current.type; // 色参照
        }
      }
    }
  }

  sweep() {
    let cleared = 0;
    outer: for (let y = ROWS - 1; y >= 0; y--) {
      for (let x = 0; x < COLS; x++) {
        if (!this.board[y][x]) continue outer;
      }
      // ラインが埋まった
      const row = this.board.splice(y, 1)[0].fill(0);
      this.board.unshift(row);
      cleared++;
      y++;
    }

    if (cleared > 0) {
      const scores = [0, 100, 300, 500, 800]; // 1〜4ライン
      this.score += scores[cleared] * this.level;
      this.lines += cleared;
      // レベル上昇（10ライン毎）
      const newLevel = Math.floor(this.lines / 10) + 1;
      if (newLevel > this.level) {
        this.level = newLevel;
        // ドロップ間隔短縮（下限 120ms）
        this.dropInterval = Math.max(120, 1000 - (this.level - 1) * 80);
      }
      this.updatePanel();
    }
  }

  hardDrop() {
    while (!this.collide(0, 1)) {
      this.current.y++;
    }
    this.lock();
  }

  rotate() {
    const rotated = rotate(this.current.matrix);
    // 蹴り（壁ずらし）
    const kicks = [0, -1, 1, -2, 2];
    for (const off of kicks) {
      if (!this.collide(off, 0, rotated)) {
        this.current.matrix = rotated;
        this.current.x += off;
        return;
      }
    }
  }

  move(dir) {
    const dx = dir; // -1 or 1
    if (!this.collide(dx, 0)) {
      this.current.x += dx;
    }
  }

  softDrop() {
    if (!this.collide(0, 1)) {
      this.current.y++;
    } else {
      this.lock();
    }
  }

  lock() {
    this.merge();
    this.sweep();
    this.spawn();
  }

  update(time = 0) {
    if (this.paused) {
      this.lastTime = time;
      this.draw();
      return;
    }
    const delta = time - this.lastTime;
    this.lastTime = time;
    this.dropCounter += delta;
    if (this.dropCounter > this.dropInterval) {
      this.softDrop();
      this.dropCounter = 0;
    }
    this.draw();
    requestAnimationFrame(t => this.update(t));
  }

  drawCell(x, y, color, context = ctx, size = BLOCK) {
    context.fillStyle = color;
    context.fillRect(x * size, y * size, size, size);
    context.strokeStyle = 'rgba(0,0,0,0.35)';
    context.lineWidth = 2;
    context.strokeRect(x * size + 1, y * size + 1, size - 2, size - 2);
  }

  drawBoard() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    // 背景グリッド
    ctx.save();
    ctx.globalAlpha = 0.15;
    ctx.strokeStyle = '#9ccaff';
    for (let x = 0; x <= COLS; x++) {
      ctx.beginPath();
      ctx.moveTo(x * BLOCK, 0);
      ctx.lineTo(x * BLOCK, ROWS * BLOCK);
      ctx.stroke();
    }
    for (let y = 0; y <= ROWS; y++) {
      ctx.beginPath();
      ctx.moveTo(0, y * BLOCK);
      ctx.lineTo(COLS * BLOCK, y * BLOCK);
      ctx.stroke();
    }
    ctx.restore();

    // 固定ブロック
    for (let y = 0; y < ROWS; y++) {
      for (let x = 0; x < COLS; x++) {
        const cell = this.board[y][x];
        if (cell) this.drawCell(x, y, COLORS[cell]);
      }
    }
  }

  drawCurrent() {
    const m = this.current.matrix;
    for (let y = 0; y < m.length; y++) {
      for (let x = 0; x < m[y].length; x++) {
        if (m[y][x]) {
          const dx = this.current.x + x;
          const dy = this.current.y + y;
          if (dy >= 0) this.drawCell(dx, dy, this.current.color);
        }
      }
    }
  }

  drawNext() {
    nextCtx.clearRect(0, 0, nextCanvas.width, nextCanvas.height);
    const m = this.next.matrix;
    const size = 24;
    const offsetX = Math.floor((nextCanvas.width / size - m[0].length) / 2);
    const offsetY = Math.floor((nextCanvas.height / size - m.length) / 2);
    for (let y = 0; y < m.length; y++) {
      for (let x = 0; x < m[y].length; x++) {
        if (m[y][x]) this.drawCell(x + offsetX, y + offsetY, this.next.color, nextCtx, size);
      }
    }
  }

  draw() {
    this.drawBoard();
    if (this.current) this.drawCurrent();
    if (this.next) this.drawNext();

    if (this.gameOver) {
      ctx.save();
      ctx.globalAlpha = 0.85;
      ctx.fillStyle = '#000';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.restore();
      ctx.fillStyle = '#fff';
      ctx.font = '28px system-ui';
      ctx.textAlign = 'center';
      ctx.fillText('Game Over', canvas.width / 2, canvas.height / 2);
      ctx.font = '18px system-ui';
      ctx.fillText('スタートで再開', canvas.width / 2, canvas.height / 2 + 30);
    }
  }
}

const game = new Game();

function handleKey(e) {
  if (game.paused && ![' ', 'Spacebar'].includes(e.key) && e.key !== ' ') return;
  switch (e.key) {
    case 'ArrowLeft':
      game.move(-1); break;
    case 'ArrowRight':
      game.move(1); break;
    case 'ArrowUp':
      game.rotate(); break;
    case 'ArrowDown':
      game.softDrop(); break;
    case ' ': // Space
      e.preventDefault();
      game.hardDrop();
      break;
  }
}

document.addEventListener('keydown', handleKey);

btnStart.addEventListener('click', () => {
  game.reset();
  if (!game._started) {
    game._started = true;
    requestAnimationFrame(t => game.update(t));
  }
});

btnPause.addEventListener('click', () => {
  if (game.gameOver) return;
  game.paused = !game.paused;
});

// 初期描画
ctx.imageSmoothingEnabled = false;
nextCtx.imageSmoothingEnabled = false;

// キャンバス実サイズ調整（CSSズレ対策）
canvas.width = COLS * BLOCK;
canvas.height = ROWS * BLOCK;

game.draw();
