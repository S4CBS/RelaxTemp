import pygame
import sys
import random
import csv
import math
from datetime import datetime

# -------------------------
# Инициализация Pygame
# -------------------------
pygame.init()
try:
    pygame.mixer.init()
except Exception as e:
    print("Warning: mixer init failed:", e)

# -------------------------
# Константы / цвета
# -------------------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FONT_SIZE = 32
RESOURCE_SIZE = 100
BUTTON_WIDTH = 220
BUTTON_HEIGHT = 50

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_BLUE = (173, 216, 230)
GREEN = (0, 128, 0)
DARK = (30, 30, 30)

# -------------------------
# Экран / шрифты
# -------------------------
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Рефлексия добытчика")
font = pygame.font.SysFont(None, FONT_SIZE)
title_font = pygame.font.SysFont(None, FONT_SIZE * 2)

# -------------------------
# Ресурсы (изображения)
# -------------------------
# Файл: mining_game_code_modifications.py
# Этот файл содержит готовые правки для замены ресурсов/цветов/промптов в вашем прототипе.
# Вставьте нужные фрагменты в ваш основной файл (замените существующие `resources`,
# `base_colors` и функцию `load_prompts`).

# -------------------------
# Ресурсы: программная тематика
# -------------------------
# Поместите иконки в папку `src/`:
#   - src/bug.png         (иконка багa)
#   - src/tests.png       (иконка тестов)
#   - src/refactor.png    (иконка рефактора)
# Можно оставить заглушки (Surface) если файлы отсутствуют.

try:
    bug_img = pygame.image.load("_internal/src/bug.png").convert_alpha()
    tests_img = pygame.image.load("_internal/src/tests.jpg").convert_alpha()
    refactor_img = pygame.image.load("_internal/src/refactor.jpg").convert_alpha()
    bug_img = pygame.transform.scale(bug_img, (RESOURCE_SIZE, RESOURCE_SIZE))
    tests_img = pygame.transform.scale(tests_img, (RESOURCE_SIZE, RESOURCE_SIZE))
    refactor_img = pygame.transform.scale(refactor_img, (RESOURCE_SIZE, RESOURCE_SIZE))
except Exception as e:
    print("Icons not found, using placeholders:", e)
    bug_img = pygame.Surface((RESOURCE_SIZE, RESOURCE_SIZE), pygame.SRCALPHA)
    bug_img.fill((200, 60, 60))
    tests_img = pygame.Surface((RESOURCE_SIZE, RESOURCE_SIZE), pygame.SRCALPHA)
    tests_img.fill((80, 180, 120))
    refactor_img = pygame.Surface((RESOURCE_SIZE, RESOURCE_SIZE), pygame.SRCALPHA)
    refactor_img.fill((100, 140, 220))

# Заменяем список ресурсов
resources = [
    {"name": "Баг", "image": bug_img, "clicks_required": 8},
    {"name": "Тесты", "image": tests_img, "clicks_required": 12},
    {"name": "Рефактор", "image": refactor_img, "clicks_required": 16}
]

# Обновляем цвета для частиц/эффектов
base_colors = {"Баг": (200, 60, 60), "Тесты": (80, 180, 120), "Рефактор": (100, 140, 220)}

# -------------------------
# Промпты (вопросы) — более релевантные разработчику
# -------------------------
def load_prompts():
    prompts = []
    try:
        with open('prompts.csv', 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                prompts.append(row['text'])
    except Exception:
        # Фолбэк: темы конкретно про код/работу
        prompts = [
            "Что сейчас мешает вам закончить задачу?",
            "Какой маленький шаг вы можете сделать прямо сейчас?",
            "Что в коде сегодня освежило ваше настроение?"
        ]
    return prompts

def save_reflection(question, answer):
    try:
        with open('reflections.csv', 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            if file.tell() == 0:
                writer.writerow(['reflection_id', 'dev_id', 'date', 'prompt_text', 'answer_text'])
            reflection_id = f"R{random.randint(1000, 9999)}"
            dev_id = "DEV" + str(random.randint(1, 50))
            date = datetime.now().strftime("%Y-%m-%d")
            writer.writerow([reflection_id, dev_id, date, question, answer])
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")

# -------------------------
# Визуальные/аудио классы
# -------------------------
class Background:
    def __init__(self):
        self.t = 0.0
    def update(self, beat=0.0):
        # beat-параметр можно использовать позже для реальной реакции на звук
        self.t += 0.018 + 0.002 * beat
    def draw(self, surf):
        # мягкий градиент, пульсирующий
        r = int(170 + 30 * math.sin(self.t))
        g = int(190 + 30 * math.sin(self.t * 0.8))
        b = int(210 + 20 * math.cos(self.t * 1.1))
        c1 = (r, g, b)
        c2 = (min(255, r + 40), min(255, g + 40), min(255, b + 40))
        # быстрый градиент по линиям
        for y in range(SCREEN_HEIGHT):
            blend = y / SCREEN_HEIGHT
            rr = int(c1[0] * (1 - blend) + c2[0] * blend)
            gg = int(c1[1] * (1 - blend) + c2[1] * blend)
            bb = int(c1[2] * (1 - blend) + c2[2] * blend)
            pygame.draw.line(surf, (rr, gg, bb), (0, y), (SCREEN_WIDTH, y))

class Particle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-2.2, 2.2)
        self.vy = random.uniform(-5.0, -2.0)
        self.life = 60
        self.color = color
        self.size = random.randint(3, 6)
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.18  # gravity
        self.life -= 1
    def draw(self, surf):
        if self.life > 0:
            alpha = max(0, int(255 * (self.life / 60)))
            s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            s.fill((*self.color, alpha))
            surf.blit(s, (int(self.x), int(self.y)))
    def is_dead(self):
        return self.life <= 0

class ClickText:
    def __init__(self, x, y, text="click"):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.alpha = 255
        self.dy = -0.9
    def update(self):
        self.y += self.dy
        self.alpha -= 4
        if self.alpha < 0:
            self.alpha = 0
    def draw(self, surface):
        text_surface = font.render(self.text, True, (10, 10, 10))
        text_surface.set_alpha(self.alpha)
        surface.blit(text_surface, (int(self.x), int(self.y)))
    def is_dead(self):
        return self.alpha <= 0

# -------------------------
# UI: Button & Slider
# -------------------------
class Button:
    def __init__(self, x, y, w, h, text, color=LIGHT_BLUE):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = (min(color[0] + 20, 255), min(color[1] + 20, 255), min(color[2] + 20, 255))
    def draw(self, surface):
        color = self.hover_color if self.is_hovered() else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=10)
        ts = font.render(self.text, True, BLACK)
        surface.blit(ts, ts.get_rect(center=self.rect.center))
    def is_hovered(self):
        return self.rect.collidepoint(pygame.mouse.get_pos())
    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)

class Slider:
    def __init__(self, x, y, w, min_val=0.0, max_val=1.0, start=0.5):
        self.rect = pygame.Rect(x, y, w, 20)
        self.min = min_val
        self.max = max_val
        self.value = start
        self.handle_w = 14
        self.dragging = False
    def draw(self, surf):
        pygame.draw.rect(surf, GRAY, self.rect, border_radius=6)
        # filled part
        filled_w = int((self.value - self.min) / (self.max - self.min) * self.rect.w)
        pygame.draw.rect(surf, LIGHT_BLUE, (self.rect.x, self.rect.y, filled_w, self.rect.h), border_radius=6)
        # handle
        hx = self.rect.x + filled_w - self.handle_w // 2
        hr = pygame.Rect(hx, self.rect.y - 3, self.handle_w, self.rect.h + 6)
        pygame.draw.rect(surf, DARK, hr, border_radius=6)
        # text value
        vts = font.render(f"{int(self.value*100)}%", True, BLACK)
        surf.blit(vts, (self.rect.right + 10, self.rect.y - 4))
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self.set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.set_from_mouse(event.pos[0])
    def set_from_mouse(self, mx):
        rel = (mx - self.rect.x) / self.rect.w
        rel = max(0.0, min(1.0, rel))
        self.value = self.min + rel * (self.max - self.min)

# -------------------------
# Основной класс игры
# -------------------------
class MiningGame:
    def __init__(self):
        # core
        self.background = Background()
        self.particles = []
        self.click_texts = []
        self.level = 0
        self.clicks = 0
        self.state = "mining"  # mining, question, transition, settings, end
        self.prompts = load_prompts()
        self.current_question = None
        self.user_input = ""
        self.input_active = False
        # UI
        self.continue_button = Button(SCREEN_WIDTH//2 - 110, SCREEN_HEIGHT - 86, BUTTON_WIDTH, BUTTON_HEIGHT, "Продолжить работу")
        self.settings_button = Button(16, 16, 130, 36, "Настройки", color=(150,200,255))
        # TRANSITION (плавные переходы)
        self.transition = {"active": False, "alpha": 0, "dir": 1, "timer": 0, "duration": 40}
        # shake/pulse
        self.shake_timer = 0
        self.shake_duration = 10
        self.shake_magnitude = 6
        self.shake_phase = 0.0
        self.shake_offset = (0,0)
        self.pulse_scale = 1.0
        self.pulse_target = 1.0
        # progress visual
        self.progress_bar_rect = pygame.Rect(80, 12, SCREEN_WIDTH - 160, 18)
        # audio
        self.sounds = {}
        try:
            self.sounds['click'] = pygame.mixer.Sound("_internal/sounds/click.wav")
            self.sounds['pop'] = pygame.mixer.Sound("_internal/sounds/pop.wav")
            self.sounds['click'].set_volume(0.6)
            self.sounds['pop'].set_volume(0.6)
        except Exception as e:
            print("Sound files not loaded:", e)
            self.sounds = {}
        # music
        self.music_playing = False
        self.music_volume = 0.35
        try:
            pygame.mixer.music.load("_internal/music/ambient.mp3")
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(-1)
            self.music_playing = True
        except Exception as e:
            print("Music not loaded:", e)
            self.music_playing = False
        # settings UI (sliders)
        self.show_settings = False
        self.music_slider = Slider(SCREEN_WIDTH//2 - 160, SCREEN_HEIGHT//2 - 20, 320, 0.0, 1.0, start=self.music_volume)
        self.sfx_slider = Slider(SCREEN_WIDTH//2 - 160, SCREEN_HEIGHT//2 + 40, 320, 0.0, 1.0, start=0.7)
        # other
        self.max_click_texts = 12

    def resource_center(self):
        return (SCREEN_WIDTH//2, SCREEN_HEIGHT//2)

    def start_transition(self):
        # запуск затухания при смене уровня
        self.transition["active"] = True
        self.transition["alpha"] = 0
        self.transition["dir"] = 1
        self.transition["timer"] = 0

    def handle_event(self, event):
        # общие hotkeys
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                if self.music_playing:
                    pygame.mixer.music.pause()
                    self.music_playing = False
                else:
                    try:
                        pygame.mixer.music.unpause()
                        self.music_playing = True
                    except:
                        pass
            if event.key == pygame.K_ESCAPE:
                if self.show_settings:
                    self.show_settings = False

        # settings interactions
        if self.show_settings:
            self.music_slider.handle_event(event)
            self.sfx_slider.handle_event(event)
            # Apply volumes live
            try:
                pygame.mixer.music.set_volume(self.music_slider.value)
            except:
                pass
            for k in ['click', 'pop']:
                if k in self.sounds:
                    try:
                        self.sounds[k].set_volume(self.sfx_slider.value)
                    except:
                        pass
            # close settings button? click outside etc. keep simple: ESC or Settings button
            if self.settings_button.is_clicked(event):
                self.show_settings = False
            return

        # not settings -> regular handling
        if self.state == "mining":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                center_x, center_y = self.resource_center()
                shake_x, shake_y = self.shake_offset
                resource_rect = pygame.Rect(center_x - RESOURCE_SIZE//2 + int(shake_x),
                                            center_y - RESOURCE_SIZE//2 + int(shake_y),
                                            RESOURCE_SIZE, RESOURCE_SIZE)
                if resource_rect.collidepoint(event.pos):
                    # click
                    self.clicks += 1
                    # particles (color by resource)
                    base_colors = {"Земля":(139,69,19), "Камень":(128,128,128), "Золото":(212,175,55)}
                    res_name = resources[self.level]["name"]
                    color = base_colors.get(res_name, (200,200,200))
                    for _ in range(8):
                        # spawn around center
                        cx = center_x + random.uniform(-12,12)
                        cy = center_y + random.uniform(-12,12)
                        self.particles.append(Particle(cx, cy, color))
                    # click text spawn
                    offsets = [(-RESOURCE_SIZE//2, -RESOURCE_SIZE), (-RESOURCE_SIZE - 20, -RESOURCE_SIZE//4),
                               (-RESOURCE_SIZE, -RESOURCE_SIZE), (RESOURCE_SIZE//2, -RESOURCE_SIZE),
                               (RESOURCE_SIZE + 10, -RESOURCE_SIZE//4), (-RESOURCE_SIZE//2, RESOURCE_SIZE//2)]
                    off = random.choice(offsets)
                    spawn_x = center_x - RESOURCE_SIZE//2 + off[0] + RESOURCE_SIZE//2 + random.randint(-8,8)
                    spawn_y = center_y - RESOURCE_SIZE//2 + off[1] + random.randint(-8,8)
                    if len(self.click_texts) < self.max_click_texts:
                        self.click_texts.append(ClickText(spawn_x, spawn_y, "click"))
                    # sound
                    if 'click' in self.sounds:
                        try: self.sounds['click'].play()
                        except: pass
                    # visual effects
                    self.shake_timer = self.shake_duration
                    self.shake_phase = random.uniform(0,10)
                    self.pulse_target = 1.08
                    # check completion
                    if self.clicks >= resources[self.level]["clicks_required"]:
                        if 'pop' in self.sounds:
                            try: self.sounds['pop'].play()
                            except: pass
                        # start transition instead of instant switch
                        self.start_transition()
                        # set state to transition; actual level increase happens after fade
                        self.state = "transition"
                        self.transition["next_state"] = "question"

        elif self.state == "question":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.continue_button.is_clicked(event):
                    if self.user_input.strip():
                        save_reflection(self.current_question, self.user_input)
                    # perform transition to next level
                    self.start_transition()
                    self.transition["next_state"] = "mining_next"  # will increment level when transition done
                    self.state = "transition"
                input_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2, 400, 40)
                self.input_active = input_rect.collidepoint(event.pos)
            if event.type == pygame.KEYDOWN and self.input_active:
                if event.key == pygame.K_RETURN:
                    if self.user_input.strip():
                        save_reflection(self.current_question, self.user_input)
                    self.start_transition()
                    self.transition["next_state"] = "mining_next"
                    self.state = "transition"
                elif event.key == pygame.K_BACKSPACE:
                    self.user_input = self.user_input[:-1]
                else:
                    if len(self.user_input) < 200:
                        self.user_input += event.unicode

        elif self.state == "end":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.continue_button.is_clicked(event):
                    pygame.quit()
                    sys.exit()

        # settings button always active
        if self.settings_button.is_clicked(event):
            self.show_settings = not self.show_settings

    def update(self):
        # background update
        self.background.update()

        # particles
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if not p.is_dead()]

        # click texts
        for ct in self.click_texts:
            ct.update()
        self.click_texts = [ct for ct in self.click_texts if not ct.is_dead()]

        # shake (micro jitter)
        if self.shake_timer > 0:
            t = (self.shake_duration - self.shake_timer) / max(1, self.shake_duration)
            dx = math.sin(self.shake_phase + t * 8.0) * (self.shake_magnitude * (1 - t))
            dy = math.cos(self.shake_phase + t * 6.0) * (self.shake_magnitude * 0.3 * (1 - t))
            dx += random.uniform(-1.0, 1.0)
            self.shake_offset = (dx, dy)
            self.shake_timer -= 1
        else:
            self.shake_offset = (0,0)

        # pulse interpolation
        self.pulse_scale += (self.pulse_target - self.pulse_scale) * 0.25
        if abs(self.pulse_scale - self.pulse_target) < 0.01:
            self.pulse_target = 1.0

        # Transition handling (fade out/in)
        if self.transition["active"]:
            self.transition["timer"] += 1
            dur = self.transition["duration"]
            # first half: fade in black overlay (dir=1), second half: fade out (dir=-1)
            # We'll implement a simple fade to black then back, and perform state change at mid-point
            if self.transition["timer"] <= dur:
                # fade alpha 0..255
                self.transition["alpha"] = int(255 * (self.transition["timer"] / dur))
            elif self.transition["timer"] <= dur * 2:
                self.transition["alpha"] = int(255 * (1 - (self.transition["timer"] - dur) / dur))
                # at exact mid-point do the state change
                if self.transition["timer"] == dur + 1:
                    next_state = self.transition.get("next_state", None)
                    if next_state == "question":
                        self.state = "question"
                        self.current_question = random.choice(self.prompts)
                        self.user_input = ""
                        self.input_active = True
                        self.clicks = 0
                    elif next_state == "mining_next":
                        # increment level and go mining (if final -> end)
                        self.level += 1
                        self.clicks = 0
                        if self.level >= len(resources):
                            self.state = "end"
                        else:
                            self.state = "mining"
                    else:
                        # fallback
                        self.state = "mining"
            else:
                # finish transition
                self.transition["active"] = False
                self.transition["alpha"] = 0
                self.transition["timer"] = 0

    def draw_progress_ui(self, surface):
        # Draw top progress bar (linear) - reflects progress in current resource
        if self.state in ("mining", "transition"):
            req = resources[self.level]["clicks_required"]
            val = max(0, min(req, self.clicks))
            pct = val / req if req > 0 else 0
            # bar
            pygame.draw.rect(surface, (230,230,230), self.progress_bar_rect, border_radius=8)
            inner_w = int(self.progress_bar_rect.w * pct)
            inner_rect = pygame.Rect(self.progress_bar_rect.x, self.progress_bar_rect.y, inner_w, self.progress_bar_rect.h)
            pygame.draw.rect(surface, (120,200,255), inner_rect, border_radius=8)
            # percentage text
            txt = font.render(f"{int(pct*100)}%", True, BLACK)
            surface.blit(txt, (self.progress_bar_rect.right + 8, self.progress_bar_rect.y - 2))

            # Circular progress around resource
            cx, cy = self.resource_center()
            radius = RESOURCE_SIZE//2 + 18
            thickness = 6
            # background arc
            pygame.draw.circle(surface, (240,240,240), (cx, cy), radius + thickness//2)
            # draw arc for progress - approximate by drawing many small lines
            segments = 80
            end_segment = int(segments * pct)
            for i in range(end_segment):
                angle = -math.pi/2 + (i / segments) * 2*math.pi
                ax = cx + int(math.cos(angle) * radius)
                ay = cy + int(math.sin(angle) * radius)
                bx = cx + int(math.cos(angle) * (radius + thickness))
                by = cy + int(math.sin(angle) * (radius + thickness))
                pygame.draw.line(surface, (120,200,255), (ax, ay), (bx, by), 2)

    def draw(self, surface):
        # background
        self.background.draw(surface)

        # draw progress UI
        self.draw_progress_ui(surface)

        # draw resource or question
        if self.state in ("mining", "transition"):
            current = resources[self.level]
            center_x, center_y = self.resource_center()
            shake_x, shake_y = self.shake_offset
            img = current["image"]
            scaled_size = (int(RESOURCE_SIZE * self.pulse_scale), int(RESOURCE_SIZE * self.pulse_scale))
            img_scaled = pygame.transform.smoothscale(img, scaled_size)
            draw_x = int(center_x - scaled_size[0]//2 + shake_x)
            draw_y = int(center_y - scaled_size[1]//2 + shake_y)
            surface.blit(img_scaled, (draw_x, draw_y))

            # particles drawn above resource
            for p in self.particles:
                p.draw(surface)

            # click texts
            for ct in self.click_texts:
                ct.draw(surface)

            # progress text
            progress_text = f"{self.clicks}/{current['clicks_required']}"
            ts = font.render(progress_text, True, BLACK)
            surface.blit(ts, (SCREEN_WIDTH//2 - ts.get_width()//2, 50))

            # name
            name_text = f"Решаем: {current['name']}"
            ns = font.render(name_text, True, BLACK)
            surface.blit(ns, (SCREEN_WIDTH//2 - ns.get_width()//2, 20))

        elif self.state == "question":
            question_surface = font.render(self.current_question, True, BLACK)
            surface.blit(question_surface, (SCREEN_WIDTH//2 - question_surface.get_width()//2, SCREEN_HEIGHT//3))
            input_rect = pygame.Rect(SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2, 400, 40)
            pygame.draw.rect(surface, GRAY if not self.input_active else LIGHT_BLUE, input_rect, border_radius=5)
            pygame.draw.rect(surface, BLACK, input_rect, 2, border_radius=5)
            input_surface = font.render(self.user_input, True, BLACK)
            surface.blit(input_surface, (input_rect.x + 10, input_rect.y + 8))
            hint_surface = font.render("Нажмите Enter чтобы продолжить", True, BLACK)
            surface.blit(hint_surface, (SCREEN_WIDTH//2 - hint_surface.get_width()//2, SCREEN_HEIGHT//2 + 50))

        elif self.state == "end":
            end_surface = title_font.render("Сессия рефлексии завершена!", True, GREEN)
            surface.blit(end_surface, (SCREEN_WIDTH//2 - end_surface.get_width()//2, SCREEN_HEIGHT//3))
            advice_surface = font.render("Вернитесь к работе с новыми силами!", True, BLACK)
            surface.blit(advice_surface, (SCREEN_WIDTH//2 - advice_surface.get_width()//2, SCREEN_HEIGHT//2))

        # draw settings button
        self.settings_button.draw(surface)

        # draw continue button always
        self.continue_button.draw(surface)

        # settings overlay
        if self.show_settings:
            # modal background
            modal = pygame.Surface((520, 220), pygame.SRCALPHA)
            modal.fill((245,245,245,230))
            mx = SCREEN_WIDTH//2 - modal.get_width()//2
            my = SCREEN_HEIGHT//2 - modal.get_height()//2
            surface.blit(modal, (mx, my))
            # title
            t = title_font.render("Настройки", True, BLACK)
            surface.blit(t, (SCREEN_WIDTH//2 - t.get_width()//2, my + 8))
            # music slider
            label1 = font.render("Громкость музыки", True, BLACK)
            surface.blit(label1, (mx + 20, my + 66))
            self.music_slider.draw(surface)
            # sfx slider
            label2 = font.render("Громкость звуков", True, BLACK)
            surface.blit(label2, (mx + 20, my + 132))
            self.sfx_slider.draw(surface)

        # draw transition overlay if active
        if self.transition["active"]:
            alpha = self.transition["alpha"]
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill((0,0,0))
            overlay.set_alpha(alpha)
            surface.blit(overlay, (0,0))

# -------------------------
# Main loop
# -------------------------
def main():
    game = MiningGame()
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game.handle_event(event)

        # apply live slider changes (music/sfx)
        if game.show_settings:
            # apply volumes each frame (safe)
            try:
                pygame.mixer.music.set_volume(game.music_slider.value)
            except:
                pass
            for k in ['click', 'pop']:
                if k in game.sounds:
                    try: game.sounds[k].set_volume(game.sfx_slider.value)
                    except: pass

        game.update()
        game.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
