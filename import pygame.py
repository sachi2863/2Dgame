import pygame
import random
import json
import os
from player_sprite import player_sprite

# カラーパレット
color_palette = {
    0: None,  # 透明
    1: (255, 220, 177),  # 肌色
    2: (100, 150, 255),  # 青い服
    3: (139, 69, 19),    # 茶色の髪
    4: (0, 0, 0),        # 黒い目
    5: (80, 80, 80),     # 灰色の靴
}

def create_sprite_surface(sprite_data, palette, scale=2):
    """ドット絵データからpygame Surfaceを作成"""
    size = len(sprite_data)
    surface = pygame.Surface((size * scale, size * scale), pygame.SRCALPHA)
    for y, row in enumerate(sprite_data):
        for x, color_id in enumerate(row):
            if color_id != 0:  # 透明でない場合
                color = palette[color_id]
                pygame.draw.rect(surface, color, (x * scale, y * scale, scale, scale))
    return surface

def load_high_scores():
    """ハイスコアを読み込む"""
    if os.path.exists('high_scores.json'):
        with open('high_scores.json', 'r') as f:
            return json.load(f)
    return []

def save_high_scores(scores):
    """ハイスコアを保存"""
    with open('high_scores.json', 'w') as f:
        json.dump(scores, f)

def update_high_scores(new_score):
    """新しいスコアを追加して上位3つを保持"""
    scores = load_high_scores()
    scores.append(new_score)
    scores.sort(reverse=True)  # 降順でソート（長い時間が上位）
    scores = scores[:3]  # 上位3つのみ保持
    save_high_scores(scores)
    return scores

def main():
    pygame.init()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption('2D Game')
    clock = pygame.time.Clock()
    
    # BGMの再生
    pygame.mixer.init()
    pygame.mixer.music.load('bgm.wav')
    pygame.mixer.music.play(-1)  # -1でループ再生
    
    # 効果音の読み込み
    scream_sound = pygame.mixer.Sound('scream.wav')
    return_sound = pygame.mixer.Sound('return.wav')
    
    # フォントの初期化
    font = pygame.font.Font(None, 48)
    title_font = pygame.font.Font(None, 72)
    
    # ゲーム状態の管理
    game_state = "start"  # "start", "playing", "gameover"
    running = True
    
    # ハイスコアを読み込み
    high_scores = load_high_scores()
    
    # プレイヤーキャラクターのスプライト作成（2倍サイズ = 32x32）
    player_surface = create_sprite_surface(player_sprite, color_palette, scale=2)
    
    # ゲーム変数の初期化用関数
    def init_game():
        nonlocal start_ticks, player_rect, balls, ball_timer
        start_ticks = pygame.time.get_ticks()
        player_rect = player_surface.get_rect(center=(320, 240))
        balls = [random_ball()]
        ball_timer = 0
    
    # 初期化変数（後で使用）
    start_ticks = 0
    player_rect = None
    balls = []
    ball_timer = 0
    elapsed_time = 0

    # 赤い球の初期化
    ball_radius = 15
    # ランダムな画面端から出現
    def random_ball():
        edge = random.choice(['top', 'bottom', 'left', 'right'])
        if edge == 'top':
            x = random.randint(ball_radius, 640 - ball_radius)
            y = -ball_radius
            dx = random.uniform(-3, 3)
            dy = random.uniform(2, 5)
        elif edge == 'bottom':
            x = random.randint(ball_radius, 640 - ball_radius)
            y = 480 + ball_radius
            dx = random.uniform(-3, 3)
            dy = -random.uniform(2, 5)
        elif edge == 'left':
            x = -ball_radius
            y = random.randint(ball_radius, 480 - ball_radius)
            dx = random.uniform(2, 5)
            dy = random.uniform(-3, 3)
        else:  # right
            x = 640 + ball_radius
            y = random.randint(ball_radius, 480 - ball_radius)
            dx = -random.uniform(2, 5)
            dy = random.uniform(-3, 3)
        return {'x': x, 'y': y, 'dx': dx, 'dy': dy}

    ball_color = (255, 0, 0)
    speed = 5
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game_state == "start" and event.key == pygame.K_SPACE:
                    game_state = "playing"
                    init_game()
                elif game_state == "gameover":
                    if event.key == pygame.K_SPACE:
                        game_state = "playing"
                        init_game()
                    elif event.key == pygame.K_ESCAPE:
                        return_sound.play()
                        pygame.time.wait(600)  # SEが鳴り終わるまで待つ
                        game_state = "start"
        
        screen.fill((0, 0, 0))  # 画面を黒で塗りつぶす
        
        if game_state == "start":
            # スタート画面
            title_text = title_font.render('DODGE GAME', True, (255, 255, 0))
            start_text = font.render('Press SPACE to Start', True, (255, 255, 255))
            instruction_text = font.render('Use Arrow Keys to Move', True, (200, 200, 200))
            
            screen.blit(title_text, (640//2 - title_text.get_width()//2, 80))
            screen.blit(start_text, (640//2 - start_text.get_width()//2, 200))
            screen.blit(instruction_text, (640//2 - instruction_text.get_width()//2, 250))
            
            # ハイスコア表示
            if high_scores:
                high_score_title = font.render('--- HIGH SCORES ---', True, (255, 200, 0))
                screen.blit(high_score_title, (640//2 - high_score_title.get_width()//2, 310))
                for i, score in enumerate(high_scores):
                    score_text = font.render(f'{i+1}. {score:.1f}s', True, (255, 255, 255))
                    screen.blit(score_text, (640//2 - score_text.get_width()//2, 360 + i * 35))
            
        elif game_state == "playing":
            # ゲームプレイ画面
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                player_rect.x -= speed
            if keys[pygame.K_RIGHT]:
                player_rect.x += speed
            if keys[pygame.K_UP]:
                player_rect.y -= speed
            if keys[pygame.K_DOWN]:
                player_rect.y += speed

            # 赤い球の移動
            for ball in balls:
                ball['x'] += ball['dx']
                ball['y'] += ball['dy']

            # 画面外に出た球を削除
            balls = [b for b in balls if -30 < b['x'] < 670 and -30 < b['y'] < 510]

            # 一定時間ごとに新しい球を追加
            ball_timer += 1
            if ball_timer > 60:  # 1秒ごと
                balls.append(random_ball())
                ball_timer = 0

            # 衝突判定
            player_center = player_rect.center
            for ball in balls:
                dist = ((player_center[0] - ball['x']) ** 2 + (player_center[1] - ball['y']) ** 2) ** 0.5
                if dist < (player_rect.width // 2 + ball_radius):
                    # 「ギャー」という効果音を再生
                    scream_sound.play()
                    # ハイスコアを更新
                    high_scores = update_high_scores(elapsed_time)
                    game_state = "gameover"
                    break

            # 経過時間を計算（秒単位）
            elapsed_time = (pygame.time.get_ticks() - start_ticks) / 1000
            
            # プレイヤーと球を描画
            screen.blit(player_surface, player_rect)
            for ball in balls:
                pygame.draw.circle(screen, ball_color, (int(ball['x']), int(ball['y'])), ball_radius)
            
            # タイマーを右上に表示
            timer_text = font.render(f'{elapsed_time:.1f}s', True, (255, 255, 255))
            screen.blit(timer_text, (640 - timer_text.get_width() - 10, 10))
        
        elif game_state == "gameover":
            # ゲームオーバー画面
            gameover_text = title_font.render('GAME OVER', True, (255, 0, 0))
            time_text = font.render(f'Your Time: {elapsed_time:.1f}s', True, (255, 255, 255))
            retry_text = font.render('SPACE: Retry', True, (200, 200, 200))
            quit_text = font.render('ESC: Back to Start', True, (200, 200, 200))
            
            screen.blit(gameover_text, (640//2 - gameover_text.get_width()//2, 80))
            screen.blit(time_text, (640//2 - time_text.get_width()//2, 180))
            
            # ハイスコア表示
            high_score_title = font.render('--- HIGH SCORES ---', True, (255, 200, 0))
            screen.blit(high_score_title, (640//2 - high_score_title.get_width()//2, 240))
            for i, score in enumerate(high_scores):
                color = (255, 255, 0) if abs(score - elapsed_time) < 0.01 else (255, 255, 255)
                score_text = font.render(f'{i+1}. {score:.1f}s', True, color)
                screen.blit(score_text, (640//2 - score_text.get_width()//2, 290 + i * 35))
            
            screen.blit(retry_text, (640//2 - retry_text.get_width()//2, 400))
            screen.blit(quit_text, (640//2 - quit_text.get_width()//2, 440))
        
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()

if __name__ == '__main__':
    main()
