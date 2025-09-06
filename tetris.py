import pygame
import random
import time

# ゲームの定数
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
GRID_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 200

# 難易度の定数
EASY = 1
NORMAL = 2
HARD = 3

# 難易度ごとの設定
DIFFICULTY_SETTINGS = {
    EASY: {
        'name': '初級',
        'fall_speed': 0.8,  # 落下速度（大きいほど遅い）
        'score_multiplier': 1.0,  # スコア倍率
        'rotation_snap': True  # 回転補正あり
    },
    NORMAL: {
        'name': '中級',
        'fall_speed': 0.5,
        'score_multiplier': 1.5,
        'rotation_snap': True
    },
    HARD: {
        'name': '上級',
        'fall_speed': 0.3,
        'score_multiplier': 2.0,
        'rotation_snap': False  # 回転補正なし
    }
}

# 色の定義（白黒ベースのクールなカラースキーム）
BLACK = (10, 10, 10)        # ほぼ黒
DARK_GRAY = (30, 30, 30)    # 暗いグレー
MEDIUM_GRAY = (60, 60, 60)  # 中間グレー
LIGHT_GRAY = (100, 100, 100) # 明るいグレー
WHITE = (240, 240, 240)     # オフホワイト
HIGHLIGHT = (255, 255, 255) # ハイライト用の白

# テトリミノの色（モノクロ調に調整）
COLORS = [
    (200, 200, 200),  # I: ほぼ白
    (180, 180, 180),  # O: 薄いグレー
    (150, 150, 150),  # T: 明るいグレー
    (120, 120, 120),  # L: やや明るいグレー
    (90, 90, 90),     # J: 中間グレー
    (60, 60, 60),     # S: やや暗いグレー
    (120, 120, 120)   # Z: やや明るいグレー（Lと同色）
]

# テトリミノの形状
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]]   # Z
]

class Tetromino:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = COLORS[SHAPES.index(shape)]
        self.rotation = 0

class Tetris:
    def __init__(self, difficulty=NORMAL):
        # Pygameの初期化
        pygame.init()
        pygame.font.init()
        
        # ハードウェアアクセラレーションを有効化
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 
                                           pygame.DOUBLEBUF | pygame.HWSURFACE)
        pygame.display.set_caption('テトリス - モノクローム')
        
        # フォントの初期化
        try:
            # システムの日本語フォントを検索
            font_paths = [
                '/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc',
                '/System/Library/Fonts/Osaka.ttf',
                'Arial'
            ]
            
            self.font = None
            for path in font_paths:
                try:
                    self.font = pygame.font.Font(path, 24)
                    self.big_font = pygame.font.Font(path, 48)
                    # テスト表示
                    test_surface = self.font.render('テスト', True, WHITE)
                    if test_surface.get_width() > 0:
                        break
                except:
                    continue
            
            if not self.font:
                self.font = pygame.font.SysFont('Arial', 24)
                self.big_font = pygame.font.SysFont('Arial', 48)
                
        except Exception as e:
            print(f'フォント初期化エラー: {e}')
            self.font = pygame.font.SysFont('Arial', 24)
            self.big_font = pygame.font.SysFont('Arial', 48)
        
        # 難易度設定
        self.difficulty = difficulty
        self.difficulty_settings = DIFFICULTY_SETTINGS[difficulty]
        self.difficulty_name = self.difficulty_settings['name']
        
        # 画面の初期化
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('簡単テトリス')
        self.clock = pygame.time.Clock()
        
        # 利用可能なフォントを確認
        print("利用可能なフォント:", pygame.font.get_fonts())
        
        # フォントの初期化（日本語対応）
        try:
            # フォントファイルを直接指定する方法に変更
            try:
                # システムのフォントディレクトリを検索
                import os
                font_path = None
                
                # 一般的な日本語フォントのパスをチェック
                possible_fonts = [
                    '/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc',  # macOS 標準日本語フォント
                    '/System/Library/Fonts/Hiragino Sans GB.ttc',
                    '/System/Library/Fonts/AppleSDGothicNeo.ttc',
                    '/Library/Fonts/Arial Unicode.ttf',
                    '/System/Library/Fonts/Supplemental/Osaka.ttf'
                ]
                
                for font in possible_fonts:
                    if os.path.exists(font):
                        font_path = font
                        break
                
                if font_path:
                    print(f'フォントを読み込みます: {font_path}')
                    # フォントサイズを大きくして読みやすくする
                    self.font = pygame.font.Font(font_path, 28)
                    self.big_font = pygame.font.Font(font_path, 48)
                else:
                    print('日本語フォントが見つかりませんでした。デフォルトフォントを使用します。')
                    self.font = pygame.font.SysFont(None, 28)
                    self.big_font = pygame.font.SysFont(None, 48)
                    
            except Exception as e:
                print(f'フォント読み込みエラー: {e}')
                print('デフォルトフォントを使用します。')
                self.font = pygame.font.SysFont(None, 28)
                self.big_font = pygame.font.SysFont(None, 48)
                
        except Exception as e:
            print(f'フォント初期化エラー: {e}')
            print('デフォルトフォントを使用します。')
            self.font = pygame.font.SysFont(None, 28)
            self.big_font = pygame.font.SysFont(None, 48)
        
        # ゲームボードの初期化
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.game_over = False
        self.paused = False
        self.exit_to_menu = False
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        # 難易度に応じた初期設定
        self.fall_speed = self.difficulty_settings['fall_speed']
        self.score_multiplier = self.difficulty_settings['score_multiplier']
        self.rotation_snap = self.difficulty_settings['rotation_snap']
        self.last_fall_time = time.time()
        
    def reset_game(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.game_over = False
        self.paused = False
        self.exit_to_menu = False
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_speed = 0.5
        self.last_fall_time = time.time()
        
    def new_piece(self):
        # ランダムなテトリミノを生成
        shape = random.choice(SHAPES)
        # 画面の中央上部に配置
        return Tetromino(GRID_WIDTH // 2 - len(shape[0]) // 2, 0, shape)
    
    def valid_move(self, piece, x, y, rotation=0):
        # 回転後の形状を取得
        rotated = self.rotate_piece(piece, rotation)
        
        # 各ブロックの位置をチェック
        for i, row in enumerate(rotated):
            for j, cell in enumerate(row):
                if cell:
                    new_x = x + j
                    new_y = y + i
                    
                    # 境界チェック
                    if (new_x < 0 or new_x >= GRID_WIDTH or 
                        new_y >= GRID_HEIGHT or 
                        (new_y >= 0 and self.grid[new_y][new_x] != 0)):
                        return False
        return True
    
    def rotate_piece(self, piece, rotation):
        # 回転を適用
        rotated = piece.shape
        for _ in range(rotation % 4):
            rotated = list(zip(*rotated[::-1]))
        return rotated
    
    def lock_piece(self):
        # 現在のピースをグリッドに固定
        for i, row in enumerate(self.current_piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    if self.current_piece.y + i < 0:
                        self.game_over = True
                        return
                    self.grid[self.current_piece.y + i][self.current_piece.x + j] = self.current_piece.color
        
        # ラインを消去
        self.clear_lines()
        
        # 新しいピースを生成
        self.current_piece = self.new_piece()
        
        # 新しいピースが配置できない場合はゲームオーバー
        if not self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y):
            self.game_over = True
    
    def clear_lines(self):
        lines_to_clear = []
        for i, row in enumerate(self.grid):
            if all(cell != 0 for cell in row):
                lines_to_clear.append(i)
        
        # 消去するラインがあればスコアを加算
        if lines_to_clear:
            lines_cleared = len(lines_to_clear)
            self.lines_cleared += lines_cleared
            
            # 難易度に応じたスコア倍率を適用
            base_score = 100 * lines_cleared * lines_cleared  # 2連鎖目以降はスコアが上がるように
            level_bonus = self.level * 0.5  # レベルが上がるごとにボーナス
            self.score += int(base_score * self.score_multiplier * (1 + level_bonus))
            
            # レベルアップ処理（難易度によってレベルアップのしやすさを調整）
            level_up_threshold = 10 if self.difficulty == HARD else 8 if self.difficulty == NORMAL else 5
            self.level = self.lines_cleared // level_up_threshold + 1
            
            # レベルに応じて落下速度を更新（難易度によって変化量を調整）
            speed_reduction = 0.03 if self.difficulty == HARD else 0.02 if self.difficulty == NORMAL else 0.01
            self.fall_speed = max(0.05, self.difficulty_settings['fall_speed'] - (self.level - 1) * speed_reduction)
            
            # ラインを消去
            for line in sorted(lines_to_clear, reverse=True):
                self.grid.pop(line)
                self.grid.insert(0, [0] * GRID_WIDTH)
    
    def draw_grid(self):
        # グリッドの背景を描画
        pygame.draw.rect(self.screen, BLACK, 
                        (0, 0, GRID_WIDTH * GRID_SIZE, GRID_HEIGHT * GRID_SIZE))
        
        # グリッド線を描画（細い線で控えめに）
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, DARK_GRAY, 
                           (0, y * GRID_SIZE), 
                           (GRID_WIDTH * GRID_SIZE, y * GRID_SIZE), 1)
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, DARK_GRAY,
                           (x * GRID_SIZE, 0),
                           (x * GRID_SIZE, GRID_HEIGHT * GRID_SIZE), 1)
        
        # 配置されたブロックを描画
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] != 0:
                    # ブロックに立体感を持たせる
                    color = self.grid[y][x]
                    rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                    pygame.draw.rect(self.screen, color, rect)
                    
                    # ハイライト（左上）
                    highlight = tuple(min(c + 40, 255) for c in color)
                    pygame.draw.line(self.screen, highlight, 
                                   (x * GRID_SIZE, y * GRID_SIZE),
                                   (x * GRID_SIZE + GRID_SIZE - 1, y * GRID_SIZE), 2)
                    pygame.draw.line(self.screen, highlight,
                                   (x * GRID_SIZE, y * GRID_SIZE),
                                   (x * GRID_SIZE, y * GRID_SIZE + GRID_SIZE - 1), 2)
                    
                    # シャドウ（右下）
                    shadow = tuple(max(c - 40, 0) for c in color)
                    pygame.draw.line(self.screen, shadow,
                                   (x * GRID_SIZE + GRID_SIZE - 1, y * GRID_SIZE),
                                   (x * GRID_SIZE + GRID_SIZE - 1, y * GRID_SIZE + GRID_SIZE - 1), 2)
                    pygame.draw.line(self.screen, shadow,
                                   (x * GRID_SIZE, y * GRID_SIZE + GRID_SIZE - 1),
                                   (x * GRID_SIZE + GRID_SIZE - 1, y * GRID_SIZE + GRID_SIZE - 1), 2)
    
    def draw_piece(self, piece):
        # 現在のピースを描画
        for i, row in enumerate(piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(self.screen, piece.color,
                                   ((piece.x + j) * GRID_SIZE,
                                    (piece.y + i) * GRID_SIZE,
                                    GRID_SIZE, GRID_SIZE))
    
    def draw_sidebar(self):
        # サイドバーの背景（グラデーション風）
        for y in range(0, SCREEN_HEIGHT, 2):
            # 上から下にかけて徐々に暗くするグラデーション
            shade = max(20, min(60, int(y / SCREEN_HEIGHT * 40)))
            pygame.draw.line(self.screen, (shade, shade, shade),
                           (GRID_WIDTH * GRID_SIZE, y),
                           (SCREEN_WIDTH, y), 2)
        
        # サイドバーの枠線
        pygame.draw.line(self.screen, LIGHT_GRAY,
                       (GRID_WIDTH * GRID_SIZE, 0),
                       (GRID_WIDTH * GRID_SIZE, SCREEN_HEIGHT), 1)
        
        # タイトル
        title = self.big_font.render('TETRIS', True, WHITE)
        self.screen.blit(title, (GRID_WIDTH * GRID_SIZE + (SIDEBAR_WIDTH - title.get_width()) // 2, 30))
        
        # セパレーター
        pygame.draw.line(self.screen, LIGHT_GRAY,
                       (GRID_WIDTH * GRID_SIZE + 20, 100),
                       (SCREEN_WIDTH - 20, 100), 1)
        
        # 難易度表示（白黒グレースケールで）
        diff_colors = {
            EASY: LIGHT_GRAY,
            NORMAL: WHITE,
            HARD: (220, 220, 220)
        }
        diff_text = self.font.render(f'難易度: {self.difficulty_name}', 
                                   True, diff_colors.get(self.difficulty, WHITE))
        self.screen.blit(diff_text, (GRID_WIDTH * GRID_SIZE + 20, 120))
        
        # スコアとレベルの表示
        info_y = 170
        info_items = [
            (f'スコア: {self.score}', WHITE),
            (f'レベル: {self.level}', LIGHT_GRAY),
            (f'消去ライン: {self.lines_cleared}', LIGHT_GRAY)
        ]
        
        for text, color in info_items:
            rendered = self.font.render(text, True, color)
            self.screen.blit(rendered, (GRID_WIDTH * GRID_SIZE + 20, info_y))
            info_y += 40
        
        # 操作方法の表示
        controls = [
            '操作方法:',
            '←→: 左右移動',
            '↑: 回転',
            '↓: 高速落下',
            'スペース: 一気に落下',
            'P: 一時停止',
            'R: リスタート',
            'ESC: 終了'
        ]
        
        for i, line in enumerate(controls):
            text = self.font.render(line, True, WHITE)
            self.screen.blit(text, (GRID_WIDTH * GRID_SIZE + 20, 300 + i * 30))
    
    def draw_game_over(self):
        # 半透明のオーバーレイ（赤みを帯びた暗い色）
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((40, 0, 0, 200))  # 赤みを帯びた暗い色
        self.screen.blit(s, (0, 0))
        
        # ゲームオーバーボックス
        game_over_bg = pygame.Surface((500, 300), pygame.SRCALPHA)
        game_over_bg.fill((20, 20, 20, 240))
        pygame.draw.rect(game_over_bg, (100, 0, 0), (0, 0, 500, 300), 2)  # 赤い枠線
        
        # ボックスを中央に配置
        bg_rect = game_over_bg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(game_over_bg, bg_rect)
        
        # ゲームオーバーテキスト（赤いグラデーション）
        game_over_text = self.big_font.render('GAME OVER', True, (200, 50, 50))
        
        # スコア表示
        score_text = self.font.render(f'最終スコア: {self.score}', True, LIGHT_GRAY)
        lines_text = self.font.render(f'消去ライン: {self.lines_cleared}', True, LIGHT_GRAY)
        level_text = self.font.render(f'到達レベル: {self.level}', True, LIGHT_GRAY)
        
        # 操作説明
        restart_text = self.font.render('R キー: 再スタート', True, WHITE)
        menu_text = self.font.render('M キー: メニューに戻る', True, WHITE)
        quit_text = self.font.render('ESC キー: 終了', True, WHITE)
        
        # テキストを中央に配置
        text_y = bg_rect.y + 50
        self.screen.blit(game_over_text, 
                        (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, text_y))
        
        text_y += 70
        for text in [score_text, lines_text, level_text]:
            self.screen.blit(text, 
                           (SCREEN_WIDTH // 2 - text.get_width() // 2, text_y))
            text_y += 35
        
        text_y += 40
        for text in [restart_text, menu_text, quit_text]:
            self.screen.blit(text, 
                           (SCREEN_WIDTH // 2 - text.get_width() // 2, text_y))
            text_y += 40
    
    def draw_pause(self):
        # 半透明のオーバーレイ（よりスタイリッシュに）
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 200))
        self.screen.blit(s, (0, 0))
        
        # ポーズテキスト（よりスタイリッシュに）
        pause_bg = pygame.Surface((400, 200), pygame.SRCALPHA)
        pause_bg.fill((30, 30, 30, 230))
        pygame.draw.rect(pause_bg, WHITE, (0, 0, 400, 200), 2)
        
        bg_rect = pause_bg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_bg, bg_rect)
        
        # テキスト
        pause_text = self.big_font.render('PAUSED', True, WHITE)
        continue_text = self.font.render('P キーで再開', True, LIGHT_GRAY)
        
        self.screen.blit(pause_text, 
                        (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 
                         SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(continue_text, 
                        (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 
                         SCREEN_HEIGHT // 2 + 20))
    
    def drop_piece(self):
        # ピースを一気に下まで落とす
        while self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
            self.current_piece.y += 1
        self.lock_piece()
    
    def run(self):
        running = True
        
        while running:
            current_time = time.time()
            
            # イベント処理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if not self.game_over and not self.paused:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_LEFT:
                            if self.valid_move(self.current_piece, self.current_piece.x - 1, self.current_piece.y):
                                self.current_piece.x -= 1
                        elif event.key == pygame.K_RIGHT:
                            if self.valid_move(self.current_piece, self.current_piece.x + 1, self.current_piece.y):
                                self.current_piece.x += 1
                        elif event.key == pygame.K_DOWN:
                            if self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                                self.current_piece.y += 1
                            else:
                                self.lock_piece()
                        elif event.key == pygame.K_UP:
                            # 回転
                            if self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y, 
                                             (self.current_piece.rotation + 1) % 4):
                                self.current_piece.rotation = (self.current_piece.rotation + 1) % 4
                                self.current_piece.shape = self.rotate_piece(self.current_piece, 1)
                        elif event.key == pygame.K_SPACE:
                            self.drop_piece()
                
                # ゲームオーバー時または一時停止中のキー操作
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p and not self.game_over:
                        self.paused = not self.paused
                    elif event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_m and self.game_over:
                        # メニューに戻る
                        self.exit_to_menu = True
                        running = False
                    elif event.key == pygame.K_ESCAPE:
                        running = False
            
            # ゲームロジックの更新
            if not self.game_over and not self.paused:
                # 自動落下
                if current_time - self.last_fall_time > self.fall_speed:
                    if self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                        self.current_piece.y += 1
                    else:
                        self.lock_piece()
                    self.last_fall_time = current_time
            
            # 描画
            self.screen.fill(BLACK)
            self.draw_grid()
            self.draw_piece(self.current_piece)
            self.draw_sidebar()
            
            if self.game_over:
                self.draw_game_over()
            elif self.paused:
                self.draw_pause()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()

def show_difficulty_menu(screen, font, big_font):
    """難易度選択メニューを表示"""
    # 画面の初期化
    screen.fill(BLACK)
    pygame.display.set_caption('テトリス - 難易度選択')
    
    # タイトル
    title = big_font.render('TETRIS', True, WHITE)
    
    # 難易度ボタンの設定
    difficulties = [
        {'level': EASY, 'name': '初級', 'color': (200, 200, 200), 'desc': 'ゆっくりした速度で始められます'},
        {'level': NORMAL, 'name': '中級', 'color': (150, 150, 150), 'desc': '標準的な難易度です'},
        {'level': HARD, 'name': '上級', 'color': (100, 100, 100), 'desc': '上級者向けの難易度です'}
    ]
    
    buttons = []
    button_width, button_height = 250, 70
    start_y = 180
    
    for i, diff in enumerate(difficulties):
        button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            start_y + i * (button_height + 15),
            button_width,
            button_height
        )
        buttons.append((diff, button_rect))
    
    # メインループ
    running = True
    clock = pygame.time.Clock()
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_clicked = False
        
        # イベント処理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左クリック
                    mouse_clicked = True
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                # 1, 2, 3 キーでも選択可能
                elif event.key == pygame.K_1:
                    return EASY
                elif event.key == pygame.K_2:
                    return NORMAL
                elif event.key == pygame.K_3:
                    return HARD
        
        # 背景
        screen.fill(BLACK)
        
        # タイトル
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        screen.blit(title, title_rect)
        
        # 難易度ボタンを描画
        for diff, rect in buttons:
            # マウスオーバー判定
            is_hovered = rect.collidepoint(mouse_pos)
            
            # ボタンの色を設定（ホバー時は明るく）
            base_color = diff['color']
            color = (
                min(base_color[0] + 40, 255),
                min(base_color[1] + 40, 255),
                min(base_color[2] + 40, 255)
            ) if is_hovered else base_color
            
            # ボタンの描画
            pygame.draw.rect(screen, color, rect, border_radius=5)
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=5)
            
            # ボタンテキスト
            text = font.render(diff['name'], True, BLACK)
            text_rect = text.get_rect(center=rect.center)
            screen.blit(text, text_rect)
            
            # 説明文
            desc = font.render(diff['desc'], True, LIGHT_GRAY)
            desc_rect = desc.get_rect(midtop=(SCREEN_WIDTH // 2, rect.bottom + 5))
            screen.blit(desc, desc_rect)
            
            # クリック判定
            if mouse_clicked and is_hovered:
                return diff['level']
        
        # 操作方法
        controls_text = font.render('1, 2, 3 キーでも選択できます', True, LIGHT_GRAY)
        controls_rect = controls_text.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        screen.blit(controls_text, controls_rect)
        
        pygame.display.flip()
        clock.tick(60)
        
        pygame.time.Clock().tick(60)

# 旧メイン関数（非使用）。新しい main() は下部に定義されています。
def main_old_deprecated():
    pass

def main():
    # Pygame 初期化
    pygame.init()
    pygame.font.init()

    # 画面の初期化（ハードウェアアクセラレーション）
    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT), pygame.DOUBLEBUF | pygame.HWSURFACE
    )
    pygame.display.set_caption('テトリス')

    # フォントの初期化（日本語優先、フォールバックあり）
    def init_fonts():
        font = None
        big_font = None
        font_candidates = [
            '/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc',
            '/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc',
            '/System/Library/Fonts/Osaka.ttf',
            'Arial'
        ]
        for p in font_candidates:
            try:
                f = pygame.font.Font(p, 26)
                bf = pygame.font.Font(p, 56)
                if f.render('テスト', True, WHITE).get_width() > 0:
                    font, big_font = f, bf
                    break
            except Exception:
                continue
        if font is None:
            font = pygame.font.SysFont('Arial', 26)
            big_font = pygame.font.SysFont('Arial', 56)
        return font, big_font

    font, big_font = init_fonts()

    # メインメニューとゲームのループ
    running = True
    while running:
        difficulty = show_difficulty_menu(screen, font, big_font)
        if difficulty is None:
            break  # 終了

        game = Tetris(difficulty)
        game.run()

        # ゲームからの戻り先を判定
        if not game.exit_to_menu:
            # ウィンドウを閉じた/ESC の場合もメニューに戻す
            pygame.display.set_caption('テトリス')
            # 続行してメニューを再表示
            continue

    pygame.quit()

if __name__ == "__main__":
    main()
