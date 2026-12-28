import os
import sys
import pygame
import arabic_reshaper
from bidi.algorithm import get_display

# 1. تهيئة Pygame
pygame.init()
WIDTH, HEIGHT = 480, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("لعبة أسئلة الذكاء")
clock = pygame.time.Clock()

# 2. دالة معالجة النص العربي
def ar(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

# 3. تحميل الخط العربي من النظام
font_candidates = [
    "/system/fonts/NotoSansArabic-Regular.ttf",
    "/system/fonts/DroidSansArabic.ttf",
    "/system/fonts/NotoNaskhArabic-Regular.ttf",
]
font_path = None
for p in font_candidates:
    if os.path.exists(p):
        font_path = p
        break

if font_path:
    font_big = pygame.font.Font(font_path, 36)
    font_med = pygame.font.Font(font_path, 26)
    font_small = pygame.font.Font(font_path, 22)
else:
    font_big = pygame.font.SysFont(None, 36)
    font_med = pygame.font.SysFont(None, 26)
    font_small = pygame.font.SysFont(None, 22)

# 4. بيانات الأسئلة والمستويات (3 مستويات × 3 أسئلة)
# ans = رقم الإجابة الصحيحة (0 إلى 3)
levels_data = [
    {
        "name": "المستوى الأول",
        "questions": [
            {"q": "كم عدد أيام الأسبوع؟", "options": ["5", "6", "7", "8"], "ans": 2},
            {"q": "ما هو أكبر كوكب؟", "options": ["المريخ", "الأرض", "المشتري", "زحل"], "ans": 2},
            {"q": "كم عدد أرجل العنكبوت؟", "options": ["6", "8", "10", "4"], "ans": 1},
        ],
    },
    {
        "name": "المستوى الثاني",
        "questions": [
            {"q": "ما هي عاصمة اليابان؟", "options": ["بكين", "طوكيو", "سيول", "باريس"], "ans": 1},
            {"q": "كم يساوي 12 × 4؟", "options": ["36", "44", "48", "52"], "ans": 2},
            {"q": "حيوان سفينة الصحراء؟", "options": ["الحصان", "الجمل", "الأسد", "الفيل"], "ans": 1},
        ],
    },
    {
        "name": "المستوى الثالث",
        "questions": [
            {"q": "كم عدد عظام الإنسان؟", "options": ["186", "206", "226", "250"], "ans": 1},
            {"q": "ما هو أطول نهر؟", "options": ["الأمازون", "النيل", "المسيسيبي", "اليانغتسي"], "ans": 1},
            {"q": "أصغر دولة في العالم؟", "options": ["مالطا", "موناكو", "الفاتيكان", "سان مارينو"], "ans": 2},
        ],
    },
]

# 5. متغيرات حالة اللعبة
STATE_MENU = "menu"
STATE_PLAY = "play"
STATE_FEEDBACK = "feedback"
STATE_LEVEL_DONE = "level_done"
STATE_GAME_OVER = "game_over"
STATE_WIN = "win"

state = STATE_MENU
level_idx = 0
q_idx = 0
score = 0
lives = 3

feedback_text = ""
feedback_color = (255, 255, 255)
feedback_end_time = 0

# ألوان
BG_COLOR = (22, 24, 38)
BOX_COLOR = (40, 44, 70)
BTN_COLOR = (55, 80, 140)
BTN_HOVER = (80, 110, 180)
GREEN = (60, 200, 100)
RED = (220, 70, 70)
YELLOW = (255, 220, 0)
WHITE = (255, 255, 255)

# دالة رسم نص في المنتصف
def draw_center(text, font, color, y):
    surf = font.render(ar(text), True, color)
    rect = surf.get_rect(center=(WIDTH // 2, y))
    screen.blit(surf, rect)

# دالة رسم زر وإرجاع الـ Rect بتاعه
def draw_button(text, x, y, w, h, font, bg=BTN_COLOR):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(screen, bg, rect, border_radius=15)
    pygame.draw.rect(screen, (120, 140, 200), rect, 2, border_radius=15)
    surf = font.render(ar(text), True, WHITE)
    screen.blit(surf, surf.get_rect(center=rect.center))
    return rect

# 6. حلقة اللعبة الرئيسية
running = True
while running:
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            # قائمة البداية
            if state == STATE_MENU:
                if start_btn.collidepoint((mx, my)):
                    level_idx = 0
                    q_idx = 0
                    score = 0
                    lives = 3
                    state = STATE_PLAY

            # أثناء اللعب (الضغط على الاختيارات)
            elif state == STATE_PLAY:
                current_q = levels_data[level_idx]["questions"][q_idx]
                for i, btn_rect in enumerate(option_rects):
                    if btn_rect.collidepoint((mx, my)):
                        if i == current_q["ans"]:
                            score += 10
                            feedback_text = "إجابة صحيحة!"
                            feedback_color = GREEN
                        else:
                            lives -= 1
                            feedback_text = "إجابة خاطئة!"
                            feedback_color = RED

                        state = STATE_FEEDBACK
                        feedback_end_time = now + 1200  # ثانية وربع للملاحظة
                        break

            # بعد انتهاء المستوى
            elif state == STATE_LEVEL_DONE:
                if next_btn.collidepoint((mx, my)):
                    level_idx += 1
                    q_idx = 0
                    state = STATE_PLAY

            # الخسارة أو الفوز
            elif state in (STATE_GAME_OVER, STATE_WIN):
                if retry_btn.collidepoint((mx, my)):
                    state = STATE_MENU

    # ---------------- الرسم حسب الحالة ----------------
    screen.fill(BG_COLOR)

    if state == STATE_MENU:
        draw_center("لعبة أسئلة الذكاء", font_big, YELLOW, 180)
        draw_center("3 مستويات - 3 محاولات", font_small, WHITE, 250)
        draw_center("اضغط في أي مكان للبدء", font_small, (180, 180, 200), 300)
        start_btn = draw_button("ابدأ اللعب", 90, 420, 300, 75, font_med, GREEN)

    elif state == STATE_PLAY:
        level_name = levels_data[level_idx]["name"]
        current_q = levels_data[level_idx]["questions"][q_idx]

        # الشريط العلوي
        draw_center(f"{level_name}", font_small, YELLOW, 50)
        draw_center(f"النقاط: {score}", font_small, WHITE, 90)
        draw_center(f"القلوب: {lives}", font_small, RED, 130)
        draw_center(f"سؤال {q_idx + 1} من 3", font_small, (180, 200, 255), 170)

        # صندوق السؤال
        q_box = pygame.Rect(30, 220, WIDTH - 60, 140)
        pygame.draw.rect(screen, BOX_COLOR, q_box, border_radius=18)
        q_surf = font_med.render(ar(current_q["q"]), True, WHITE)
        screen.blit(q_surf, q_surf.get_rect(center=q_box.center))

        # أزرار الاختيارات (4 أزرار)
        option_rects = []
        start_y = 390
        for i, opt in enumerate(current_q["options"]):
            r = draw_button(opt, 50, start_y + i * 85, WIDTH - 100, 68, font_med, BTN_COLOR)
            option_rects.append(r)

    elif state == STATE_FEEDBACK:
        level_name = levels_data[level_idx]["name"]
        current_q = levels_data[level_idx]["questions"][q_idx]

        draw_center(f"{level_name}", font_small, YELLOW, 50)
        draw_center(f"النقاط: {score}", font_small, WHITE, 90)
        draw_center(f"القلوب: {lives}", font_small, RED, 130)

        q_box = pygame.Rect(30, 220, WIDTH - 60, 140)
        pygame.draw.rect(screen, BOX_COLOR, q_box, border_radius=18)
        q_surf = font_med.render(ar(current_q["q"]), True, WHITE)
        screen.blit(q_surf, q_surf.get_rect(center=q_box.center))

        # عرض النتيجة
        fb_surf = font_big.render(ar(feedback_text), True, feedback_color)
        screen.blit(fb_surf, fb_surf.get_rect(center=(WIDTH // 2, 500)))

        # الانتقال بعد انتهاء الوقت
        if now >= feedback_end_time:
            if lives <= 0:
                state = STATE_GAME_OVER
            else:
                q_idx += 1
                if q_idx >= len(levels_data[level_idx]["questions"]):
                    if level_idx == len(levels_data) - 1:
                        state = STATE_WIN
                    else:
                        state = STATE_LEVEL_DONE
                else:
                    state = STATE_PLAY

    elif state == STATE_LEVEL_DONE:
        draw_center("أحسنت! انتهى المستوى", font_big, GREEN, 250)
        draw_center(f"النقاط الحالية: {score}", font_med, WHITE, 330)
        next_btn = draw_button("المستوى التالي", 90, 430, 300, 75, font_med, YELLOW)

    elif state == STATE_GAME_OVER:
        draw_center("انتهت المحاولات!", font_big, RED, 250)
        draw_center(f"مجموع نقاطك: {score}", font_med, WHITE, 330)
        retry_btn = draw_button("العودة للقائمة", 90, 430, 300, 75, font_med, BTN_COLOR)

    elif state == STATE_WIN:
        draw_center("مبروك! فزت باللعبة", font_big, GREEN, 230)
        draw_center(f"نقاطك النهائية: {score}", font_med, YELLOW, 310)
        draw_center("أنت عبقري!", font_med, WHITE, 370)
        retry_btn = draw_button("العب من جديد", 90, 450, 300, 75, font_med, GREEN)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
