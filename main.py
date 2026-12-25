import os
os.environ["SDL_HINT_ORIENTATIONS"] = "LandscapeLeft LandscapeRight"
import pygame
from pygame._sdl2.video import Window, Renderer, Texture
from sys import exit
from random import randint, choice, uniform

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def asset_path(relative_path):
	return os.path.join(BASE_DIR, relative_path)

def get_user_info_file():
	try:
		from jnius import autoclass
		PythonActivity = autoclass("org.kivy.android.PythonActivity")
		files_dir = PythonActivity.mActivity.getExternalFilesDir(None).getAbsolutePath()
		return os.path.join(files_dir, "user_info.txt")
	except Exception:
		return os.path.join(BASE_DIR, "com.jraymond.games.pixelrunner", "files", "user info","user_info.txt")


USER_INFO_FILE = get_user_info_file()

string = "Language: "
TEXTS = {
	f"		{string}español,": {
		"choose_lang": "Elige un idioma",
		"title": "Pixel Runner",
		"start": 'Pulsa "SPACE" o haz clic para empezar',
		"game_over": "Juego terminado!",
		"score": "Puntos",
		"new_high_score": "Nuevo Record!"
	},
	f"		{string}English (USA),": {
		"choose_lang": "Choose a Language",
		"title": "Pixel Runner",
		"start": 'Press "SPACE" or click to start',
		"game_over": "Game Over!",
		"score": "Score",
		"new_high_score": "New high score!",
	},
	f"		{string}Filipino,": {
		"choose_lang": "Pumili ng isang wika",
		"title": "Pixel Runner",
		"start": 'Pindutin ang "SPACE" o i-click para magsimula',
		"game_over": "Tapos na ang laro!",
		"score": "Puntos",
		"new_high_score": "Bagong pinakamataas na puntos!",
	},
}

LANG_MENU_FLAGS = [
	("español", (240, 134, 120, 72), asset_path("graphics/flags/es.png"), (210, 40, 40)),
	("English", (240, (134+76), 120, 72), asset_path("graphics/flags/en.png"), (30, 80, 190)),
	("Filipino", (240, ((134+76)+70), 120, 72), asset_path("graphics/flags/fil.png"), (15, 45, 130)),
]


def is_new_player():
	return not os.path.exists(USER_INFO_FILE)


def _to_texts_key(value):
	name = value.strip().rstrip(",")
	if ": " in name:
		name = name.split(": ", 1)[1].strip().rstrip(",")
	if name == "English":
		name = "English (USA)"
	return f"\t\t{string}{name},"


def load_lang():
	if os.path.exists(USER_INFO_FILE):
		with open(USER_INFO_FILE, "r", encoding="utf-8") as f:
			lines = f.read().splitlines()
		if len(lines) > 2:
			key = _to_texts_key(lines[2])
			if key in TEXTS:
				return key
	return f"\t\t{string}English (USA),"


def tr(key):
	return TEXTS.get(current_lang, TEXTS[f"\t\t{string}English (USA),"]).get(key, key)


def load_high_score():
	if os.path.exists(USER_INFO_FILE):
		with open(USER_INFO_FILE, "r", encoding="utf-8") as f:
			lines = f.read().splitlines()
		if len(lines) > 3 and ": " in lines[3]:
			return int(lines[3].split(": ")[1].rstrip(","))
	return 0



def save_info(lang, best_score=0):
	os.makedirs(os.path.dirname(USER_INFO_FILE), exist_ok=True)
	with open(USER_INFO_FILE, "w", encoding="utf-8") as f:
		f.write("User's info: {\n")
		f.write("	Game: {\n")
		f.write(f"		{string}{lang},\n")
		f.write(f"		High Score: {best_score},\n")
		f.write("	},\n")
		f.write("}\n")

	

def random_color():
	return (randint(0, 255), randint(0, 255), randint(0, 255))


def draw_surface(surface, destination):
	texture = surface_textures[id(surface)]
	if isinstance(destination, pygame.Rect):
		rect = destination
	else:
		rect = pygame.Rect(destination, surface.get_size())
	texture.draw(dstrect=rect)


def rebuild_ui_textures():
	global game_name, gn_rect, instruction, instr_rect, game_over, go_rect
	global lang_header, lang_header_rect, score_texture_key, game_over_score_value

	lang_header = font.render(tr("choose_lang"), False, "Light Green")
	lang_header_rect = lang_header.get_rect(center=(400, 70))
	game_name = font.render(tr("title"), False, "Light Green")
	gn_rect = game_name.get_rect(center=(400, 75))
	instruction = font.render(tr("start"), False, "Green3")
	instr_rect = instruction.get_rect(center=(400, 325))
	game_over = font.render(tr("game_over"), False, "Light Green")
	go_rect = game_over.get_rect(center=(400, 75))

	for surf in (lang_header, game_name, instruction, game_over):
		surface_textures[id(surf)] = Texture.from_surface(renderer, surf)

	score_texture_key = None
	game_over_score_value = None
	nhs_texture_color = None

def display_score():
	global score_rect, score_texture, score_texture_key
	time = int((pygame.time.get_ticks() / 1000) - start_time + bonus_score)
	texture_key = (time, score_color, current_lang)
	if texture_key != score_texture_key:
		score_surf = font.render(f"{tr('score')}: {time}", False, score_color)
		score_texture = Texture.from_surface(renderer, score_surf)
		score_rect = score_surf.get_rect(center=(400, 75))
		score_texture_key = texture_key
	score_texture.draw(dstrect=score_rect)
	return time


def player_animation():
	global player_surf, player_index, player_mask, player_rect
	old_midbottom = player_rect.midbottom
	if player_rect.bottom < 300:
		player_surf = player_jump
		player_index = 0
		player_mask = player_jump_mask
	else:
		player_index += 0.15
		if player_index >= len(player_frames):
			player_index = 0
		frame_index = int(player_index)
		player_surf = player_frames[frame_index]
		player_mask = player_masks[frame_index]
	player_rect = player_surf.get_rect(midbottom=old_midbottom)


def obstacle_movement(obstacle_list):
	if obstacle_list:
		for obstacle_rect in obstacle_list:
			if obstacle_rect.width in (spike_surf.get_width(), cactus_surf.get_width()):
				obstacle_rect.x -= 6
			else:
				obstacle_rect.x -= 7
			if obstacle_rect.bottom < 300:
				draw_surface(fly_surf, obstacle_rect)
			elif obstacle_rect.width == spike_surf.get_width():
				draw_surface(spike_surf, obstacle_rect)
			elif obstacle_rect.width == cactus_surf.get_width():
				draw_surface(cactus_surf, obstacle_rect)
			else:
				draw_surface(snail_surf, obstacle_rect)
		return [obstacle for obstacle in obstacle_list if obstacle.x > -100]
	return []


def collisions(player, obstacles):
	if obstacles:
		for obstacle_rect in obstacles:
			if player.colliderect(obstacle_rect):
				if obstacle_rect.bottom < 300:
					obs_mask = fly_mask
				elif obstacle_rect.width == spike_surf.get_width():
					obs_mask = spike_mask
				elif obstacle_rect.width == cactus_surf.get_width():
					obs_mask = cactus_mask
				else:
					obs_mask = snail_mask
				offset = (obstacle_rect.x - player.x, obstacle_rect.y - player.y)
				if player_mask.overlap(obs_mask, offset):
					return False
	return True


def coin_blitting(coin_list):
	if coin_list:
		for coin in coin_list:
			coin["rect"].x -= 6
			draw_surface(coin["surf"], coin["rect"])
		return [coin for coin in coin_list if coin["rect"].x > -100]
	return []


popups_list = []


def coin_collision(player, coins):
	global bonus_score
	if coins:
		for coin in coins[:]:
			if player.colliderect(coin["rect"]):
				bonus_score += coin["bonus"]
				coin_sound.play()

				star_copy = star_surf.copy()
				star_rect = star_copy.get_rect(center=coin["rect"].center)
				popups_list.append({"surf": star_copy, "texture": Texture.from_surface(renderer, star_copy), "rect": star_rect, "alpha": 255, "move_y": -1, "move_x": -6, "scale": 1.0, "grow": 0.005})

				text_surf = font.render(f"+{coin['bonus']}", False, "Gold")
				text_rect = text_surf.get_rect(midbottom=coin["rect"].midtop)
				popups_list.append({"surf": text_surf, "texture": Texture.from_surface(renderer, text_surf), "rect": text_rect, "alpha": 255, "move_y": -1, "move_x": -6, "scale": 1.0, "grow": 0})

				coins.remove(coin)


dust_list = []


def spawn_landing_dust(pos):
	for _ in range(randint(14, 18)):
		radius = randint(4, 8)
		surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
		pygame.draw.circle(surf, (235, 235, 235), (radius, radius), radius)
		dust_list.append({
			"x": pos[0] + randint(-16, 16),
			"y": 300 + randint(-2, 4),
			"vx": uniform(-5.0, 2.5),
			"vy": uniform(-2.8, -0.5),
			"radius": radius,
			"texture": Texture.from_surface(renderer, surf),
			"alpha": 230,
		})


def dust_blitting(particles):
	if particles:
		for p in particles[:]:
			p["x"] += p["vx"]
			p["y"] += p["vy"]
			p["vy"] += 0.12
			p["alpha"] -= 7
			p["radius"] = max(1, p["radius"] - 0.08)

			if p["alpha"] <= 0:
				particles.remove(p)
			else:
				size = max(1, int(p["radius"]))
				p["texture"].alpha = int(p["alpha"])
				p["texture"].draw(dstrect=pygame.Rect(p["x"] - size, p["y"] - size, size * 2, size * 2))
		return particles
	return []


def popup_blitting(popup_list):
	if popup_list:
		for popup in popup_list[:]:
			popup["rect"].y += popup["move_y"]
			popup["rect"].x += popup["move_x"]
			popup["alpha"] -= 7
			if popup["alpha"] <= 0:
				popup_list.remove(popup)
			else:
				if popup["grow"] > 0:
					old_center = popup["rect"].center
					scaled_size = (
						max(1, int(popup["surf"].get_width() * popup["scale"])),
						max(1, int(popup["surf"].get_height() * popup["scale"])),
					)
					popup["rect"] = pygame.Rect((0, 0), scaled_size)
					popup["rect"].center = old_center
					popup["scale"] += popup["grow"]
				popup["texture"].alpha = popup["alpha"]
				popup["texture"].draw(dstrect=popup["rect"])
		return [popup for popup in popup_list if popup["rect"].x > -100]
	return []


def deco_movement(decos_list):
	for deco in decos_list:
		deco["rect"].x -= 4
		if game_rect.colliderect(deco["rect"]):
			draw_surface(deco["surf"], deco["rect"])
	return [d for d in decos_list if d["rect"].right > 0]


def bush_movement(bushes):
	if bushes:
		for bush in bushes:
			bush.x -= 5
			if game_rect.colliderect(bush):
				draw_surface(bush_surf, bush)
		return [b for b in bushes if b.right > 0]
	return []


pygame.init()
pygame.mixer.init()
game_w, game_h = 800, 400
window = Window(title="Runner", size=(game_w, game_h), fullscreen=True)
renderer = Renderer(window, accelerated=1)
renderer.logical_size = (game_w, game_h)
game_rect = pygame.Rect(0, 0, game_w, game_h)
clock = pygame.time.Clock()
font = pygame.font.Font(asset_path("font/Pixeltype.ttf"), 50)
font_1 = pygame.font.Font(asset_path("font/Pïxeltype.ttf"), 25)

show_lang_menu = is_new_player()
current_lang = load_lang()
high_score = load_high_score()

game_active = False
start_time = 0
score = 0
bonus_score = 0
time = int(pygame.time.get_ticks() / 1000)
is_new_high_score = False

sky_x1 = 0
sky_x2 = 800
sky_surf = pygame.image.load(asset_path("graphics/Sky.png"))
sky_surf2 = pygame.transform.flip(sky_surf, True, False)
ground_x1 = 0
ground_x2 = 800
ground_surf = pygame.image.load(asset_path("graphics/ground.png"))
ground_surf2 = pygame.transform.flip(ground_surf, True, False)
pygame.mixer.music.load(asset_path("music/music.ogg"))
pygame.mixer.music.play(loops=-1)

snail_1 = pygame.image.load(asset_path("graphics/snail/snail1.png"))
snail_2 = pygame.image.load(asset_path("graphics/snail/snail2.png"))
snail_frames = [snail_1, snail_2]
snail_index = 0
snail_surf = snail_frames[snail_index]

fly_1 = pygame.image.load(asset_path("graphics/fly/fly1.png"))
fly_2 = pygame.image.load(asset_path("graphics/fly/fly2.png"))
fly_frames = [fly_1, fly_2]
fly_index = 0
fly_surf = fly_frames[fly_index]

spike_surf = pygame.image.load(asset_path("graphics/spike.png"))
cactus_surf = pygame.image.load(asset_path("graphics/cactus.png"))

obstacle_rect_list = []

deco_surfaces = []
for i in range(1, 10):
	img = pygame.image.load(asset_path(f"graphics/background decos/combination{i}.png"))
	img = pygame.transform.smoothscale(img, (img.get_width() * 75 // 100, img.get_height() * 75 // 100))
	deco_surfaces.append(img)
deco_list = []

bush_img = pygame.image.load(asset_path("graphics/background decos/bush.png"))
bush_surf = pygame.transform.scale(bush_img, (int(bush_img.get_width() * 1.4), int(bush_img.get_height() * 1.4)))
bush_list = []

bronze_coin = pygame.image.load(asset_path("graphics/coin/bronze_coin.png"))
silver_coin = pygame.image.load(asset_path("graphics/coin/silver_coin.png"))
gold_coin = pygame.image.load(asset_path("graphics/coin/gold_coin.png"))
coins_list = []
coin_sound = pygame.mixer.Sound(asset_path("music/pickupCoin.wav"))
coin_sound.set_volume(2.0)

star_surf = pygame.image.load(asset_path("graphics/star.png"))

player_stand = pygame.image.load(asset_path("graphics/player/player_stand.png"))
stand_surf = pygame.transform.scale2x(player_stand)
ss_rect = stand_surf.get_rect(center=(400, 200))
player_walk1 = pygame.image.load(asset_path("graphics/player/player_walk_1.png"))
player_walk2 = pygame.image.load(asset_path("graphics/player/player_walk_2.png"))
player_jump = pygame.image.load(asset_path("graphics/player/jump.png"))
player_frames = [player_walk1, player_walk2]
player_masks = [pygame.mask.from_surface(frame) for frame in player_frames]
player_jump_mask = pygame.mask.from_surface(player_jump)
player_index = 0
player_surf = player_frames[int(player_index)]
player_rect = player_surf.get_rect(midbottom=(100, 300))
player_grav = 0
jump_sound = pygame.mixer.Sound(asset_path("music/jump.wav"))
score_color = (255, 255, 255)

español = font_1.render("español", False, "Black")
english = font_1.render("English (USA)", False, "Black")
filipino = font_1.render("Tagalog/Filipino", False, "Black")

player_mask = player_masks[0]
snail_mask = pygame.mask.from_surface(snail_surf)
fly_mask = pygame.mask.from_surface(fly_surf)
spike_mask = pygame.mask.from_surface(spike_surf)
cactus_mask = pygame.mask.from_surface(cactus_surf)

surface_textures = {}
initial_surfaces = [
	sky_surf, sky_surf2, ground_surf, ground_surf2,
	*snail_frames, *fly_frames, spike_surf, cactus_surf, *deco_surfaces,
	bush_img, bush_surf, bronze_coin, silver_coin, gold_coin, star_surf,
	player_stand, stand_surf, *player_frames, player_jump, español,
	filipino, english
]
for surface in initial_surfaces:
	if id(surface) not in surface_textures:
		surface_textures[id(surface)] = Texture.from_surface(renderer, surface)

for deco_surf in deco_surfaces:
	deco_texture = surface_textures[id(deco_surf)]
	deco_texture.blend_mode = pygame.BLENDMODE_BLEND
	deco_texture.alpha = 165
bush_texture = surface_textures[id(bush_surf)]
bush_texture.blend_mode = pygame.BLENDMODE_BLEND
bush_texture.alpha = 195

flag_textures = {}
flag_rects = {}
for code, rect_tuple, img_rel_path, fallback_color in LANG_MENU_FLAGS:
	box_rect = pygame.Rect(rect_tuple)
	img_path = asset_path(img_rel_path)
	if os.path.exists(img_path):
		raw_surf = pygame.image.load(img_path)
		scale = min(box_rect.w / raw_surf.get_width(), box_rect.h / raw_surf.get_height())
		scaled_size = (
			max(1, round(raw_surf.get_width() * scale)),
			max(1, round(raw_surf.get_height() * scale)),
		)
		f_surf = pygame.transform.scale(raw_surf, scaled_size)
		f_rect = f_surf.get_rect(center=box_rect.center)
	else:
		f_rect = box_rect.copy()
		f_surf = pygame.Surface(f_rect.size, pygame.SRCALPHA)
		f_surf.fill(fallback_color)
	flag_rects[code] = f_rect
	flag_textures[code] = Texture.from_surface(renderer, f_surf)
	
nhs_color = (255, 255, 255)
nhs_texture_color = None

score_texture = None
score_texture_key = None
game_over_score_texture = None
game_over_score_value = None
game_over_score_rect = None
rebuild_ui_textures()

was_in_air = False

random_timer = pygame.USEREVENT + 1
pygame.time.set_timer(random_timer, 350)
spawn_timer = pygame.USEREVENT + 2
pygame.time.set_timer(spawn_timer, 1400)
coin_timer = pygame.USEREVENT + 3
pygame.time.set_timer(coin_timer, 7700)
snail_animation = pygame.USEREVENT + 4 
pygame.time.set_timer(snail_animation, 400)
fly_animation = pygame.USEREVENT + 5 
pygame.time.set_timer(fly_animation, 250)
deco_spawn = pygame.USEREVENT + 6
pygame.time.set_timer(deco_spawn, 2300)
bush_spawn = pygame.USEREVENT + 7
pygame.time.set_timer(bush_spawn, 1400)
time_passed = 0
while True:
	for e in pygame.event.get():
		if e.type == pygame.QUIT:
			pygame.quit()
			exit()
		if e.type == pygame.KEYDOWN and e.key == pygame.K_F4 and (e.mod & pygame.KMOD_ALT):
			pygame.quit()
			exit()

		if show_lang_menu:
			if e.type == pygame.MOUSEBUTTONDOWN:
				clicked_flag = next((code for code in flag_rects if flag_rects[code].collidepoint(e.pos)), None)
				if clicked_flag:
					current_lang = f"\t\t{string}{clicked_flag},"
					save_info(clicked_flag, high_score)
					rebuild_ui_textures()
					show_lang_menu = False
		elif game_active:
			if e.type == pygame.MOUSEBUTTONDOWN and player_rect.bottom >= 300:
				player_grav -= 20
				jump_sound.play()
			if e.type == pygame.KEYDOWN:
				if e.key == pygame.K_SPACE and player_rect.bottom >= 300:
					player_grav -= 20
					jump_sound.play()
			if e.type == random_timer:
				score_color = random_color()
			if e.type == snail_animation:
				snail_index = 1 if snail_index == 0 else 0
				snail_surf = snail_frames[snail_index]
				snail_mask = pygame.mask.from_surface(snail_surf)
			if e.type == fly_animation:
				fly_index = 1 if fly_index == 0 else 0
				fly_surf = fly_frames[fly_index]
				fly_mask = pygame.mask.from_surface(fly_surf)
			if e.type == spawn_timer:
				random_number = randint(0, 5)
				if random_number in (1, 2):
					new_obs = snail_surf.get_rect(midbottom=(randint(900, 1100), 300))
				elif random_number == 3:
					new_obs = spike_surf.get_rect(midbottom=(randint(900, 1100), 300))
				elif random_number in (4, 5):
					new_obs = cactus_surf.get_rect(midbottom=(randint(900, 1100), 300))
				else:
					new_obs = fly_surf.get_rect(midbottom=(randint(900, 1100), 210))

				obs_safe = True
				if obstacle_rect_list:
					last_obs = obstacle_rect_list[-1]
					if new_obs.x - last_obs.right < 320:
						obs_safe = False
				coin_safe = True
				for coin in coins_list:
					c_rect = coin["rect"]
					danger_zone = pygame.Rect(c_rect.x - 100, 0, c_rect.width + 450, 400)
					if danger_zone.colliderect(new_obs):
						coin_safe = False
						break
				if coin_safe and obs_safe:
					obstacle_rect_list.append(new_obs)
			if e.type == coin_timer:
				coin_y = 210 if randint(0, 2) else 300
				random_number = randint(0, 3)
				if random_number in (0, 1):
					surf, bonus = bronze_coin, 3
				elif random_number == 2:
					surf, bonus = silver_coin, 5
				else:
					surf, bonus = gold_coin, 7
				new_rect = surf.get_rect(midbottom=(randint(900, 1100), coin_y))
				safe_zone = pygame.Rect(new_rect.x - 350, 0, new_rect.width + 700, 400)
				if not any(safe_zone.colliderect(obs) for obs in obstacle_rect_list):
					coins_list.append({"rect": new_rect, "surf": surf, "bonus": bonus})
			if e.type == deco_spawn:
				if not deco_list or deco_list[-1]["rect"].right < 850:
					chosen_surf = choice(deco_surfaces)
					deco_rect = chosen_surf.get_rect(midbottom=(randint(900, 1100), 300))
					deco_list.append({"surf": chosen_surf, "rect": deco_rect})
			if e.type == bush_spawn:
				if not bush_list or bush_list[-1].right < 850:
					bush_list.append(bush_surf.get_rect(midbottom=(randint(900, 1100), 300)))
		else:
			if e.type == pygame.MOUSEBUTTONDOWN:
				game_active = True
				start_time = int(pygame.time.get_ticks() / 1000)
				bonus_score = 0
				is_new_high_score = False
			if e.type == pygame.KEYDOWN:
				if e.key == pygame.K_SPACE:
					game_active = True
					start_time = int(pygame.time.get_ticks() / 1000)
					bonus_score = 0
					is_new_high_score = False

	renderer.draw_color = (94, 129, 162, 255)
	renderer.fill_rect(game_rect)
	if show_lang_menu:
		draw_surface(lang_header, lang_header_rect)
		for code in flag_rects:
			f_rect = flag_rects[code]
			flag_textures[code].draw(dstrect=f_rect)
		draw_surface(español, (370, 155))
		draw_surface(filipino, (370, ((155+76)+70)))
		draw_surface(english, (370, (155+76)))

	elif game_active:
		sky_x1 -= 0.3
		sky_x2 -= 0.3
		if sky_x1 <= -800: sky_x1 = sky_x2 + 800
		if sky_x2 <= -800: sky_x2 = sky_x1 + 800
		draw_surface(sky_surf, (sky_x1, 0))
		draw_surface(sky_surf2, (sky_x2, 0))
		ground_x1 -= 6
		ground_x2 -= 6
		if ground_x1 <= -800: ground_x1 = ground_x2 + 800
		if ground_x2 <= -800: ground_x2 = ground_x1 + 800
		draw_surface(ground_surf, (ground_x1, 300))
		draw_surface(ground_surf2, (ground_x2, 300))
		score = display_score()
		deco_list = deco_movement(deco_list)
		bush_list = bush_movement(bush_list)
		player_animation()
		if player_rect.bottom >= 300:
			if was_in_air:
				spawn_landing_dust(player_rect.midbottom)
				was_in_air = False
		else:
			was_in_air = True
		player_grav += 1
		player_rect.y += player_grav
		if player_rect.bottom >= 300:
			player_rect.bottom = 300
			player_grav = 0
		draw_surface(player_surf, player_rect)
		dust_list = dust_blitting(dust_list)
		obstacle_rect_list = obstacle_movement(obstacle_rect_list)
		coins_list = coin_blitting(coins_list)
		coin_collision(player_rect, coins_list)
		popups_list = popup_blitting(popups_list)
		game_active = collisions(player_rect, obstacle_rect_list)
		if not game_active and score > high_score:
			high_score = score
			is_new_high_score = True
			lang_name = current_lang.split(": ")[-1].rstrip(",") if current_lang else "English (USA)"
			save_info(lang_name, high_score)
	else:
		current_time = pygame.time.get_ticks()
		obstacle_rect_list.clear()
		coins_list.clear()
		popups_list.clear()
		deco_list.clear()
		bush_list.clear()
		dust_list.clear()
		player_rect.bottom = 300
		draw_surface(stand_surf, ss_rect)
		if score == 0:
			draw_surface(game_name, gn_rect)
			draw_surface(instruction, instr_rect)
		else:
			if score != game_over_score_value:
				score_message = font.render(f"{tr('score')}: {score}", False, "Green3")
				game_over_score_texture = Texture.from_surface(renderer, score_message)
				game_over_score_rect = score_message.get_rect(center=(400, 325))
				game_over_score_value = score
			game_over_score_texture.draw(dstrect=game_over_score_rect)

			if is_new_high_score:
				if current_time - time_passed >= 350:
					nhs_color = random_color()
					time_passed = current_time
				if nhs_color != nhs_texture_color:
					nhs_message = font.render(tr("new_high_score"), False, nhs_color)
					nhs_texture = Texture.from_surface(renderer, nhs_message)
					nhs_rect = nhs_message.get_rect(center=(400, 75))
					nhs_texture_color = nhs_color
				nhs_texture.draw(dstrect=nhs_rect)
			else:
				draw_surface(game_over, go_rect)


	renderer.present()
	clock.tick(60)
