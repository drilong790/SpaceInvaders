import pygame

from model import GameModel
from settings import FPS
from view import GameView


class GameController:
    def __init__(self, model, view, audio=None):
        self.model = model
        self.view = view
        self.audio = audio
        self.clock = pygame.time.Clock()
        self.running = True
        self._music_state = None
        self._music_volume = None

    def _save_record(self):
        if not self.model.score_saved:
            self.model.save_score()

    def _menu_sound(self):
        if self.audio is not None:
            self.audio.play("menu", self.model.sfx_volume)

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type != pygame.KEYDOWN:
                continue

            state = self.model.state
            if (
                state == GameModel.GAME_OVER
                and event.key == pygame.K_r
                and not self.model.player_name
            ):
                self.model.start()
                continue
            if state in (GameModel.GAME_OVER, GameModel.VICTORY) and event.unicode:
                if event.unicode.isalnum() or event.unicode in " _-":
                    self.model.add_player_name(event.unicode)
                    continue
            if event.key == pygame.K_ESCAPE:
                if state in (GameModel.PLAYING, GameModel.BOSS_BATTLE, GameModel.PAUSED):
                    self.model.toggle_pause()
                elif state != GameModel.MENU:
                    self.model._set_state(GameModel.MENU)
                else:
                    return False
            elif state == GameModel.MENU:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.model.move_menu(-1)
                    self._menu_sound()
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.model.move_menu(1)
                    self._menu_sound()
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._menu_sound()
                    if (
                        event.key == pygame.K_SPACE
                        and self.model.MENU_ITEMS[self.model.menu_index] == "Exit Game"
                    ):
                        self.model.start()
                    elif self.model.activate_menu_item() is False:
                        return False
            elif state == GameModel.SETTINGS:
                if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                    self.model.settings_index = 1 - self.model.settings_index
                    self._menu_sound()
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.model.change_setting(-1)
                    self._menu_sound()
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.model.change_setting(1)
                    self._menu_sound()
            elif state in (GameModel.HOW_TO_PLAY, GameModel.HIGH_SCORES):
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.model._set_state(GameModel.MENU)
            elif state == GameModel.PAUSED:
                if event.key in (pygame.K_p, pygame.K_RETURN):
                    if event.key == pygame.K_RETURN:
                        self.model._set_state(GameModel.MENU)
                    else:
                        self.model.toggle_pause()
            elif state == GameModel.WAVE_COMPLETED and event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                self.model.wave_transition_timer = 0
            elif state == GameModel.UPGRADES:
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    self.model.upgrade_index = (self.model.upgrade_index - 1) % 3
                    self._menu_sound()
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.model.upgrade_index = (self.model.upgrade_index + 1) % 3
                    self._menu_sound()
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.model.choose_upgrade(
                        ("weapon", "engine", "hull")[event.key - pygame.K_1]
                    )
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.model.choose_upgrade(
                        ("weapon", "engine", "hull")[self.model.upgrade_index]
                    )
            elif state in (GameModel.GAME_OVER, GameModel.VICTORY):
                if event.key == pygame.K_BACKSPACE:
                    self.model.player_name = self.model.player_name[:-1]
                elif event.key == pygame.K_RETURN:
                    self._save_record()
                    if state == GameModel.VICTORY:
                        self.model.name_editing = False
        return True

    def _read_input(self):
        if self.model.state not in (GameModel.PLAYING, GameModel.BOSS_BATTLE):
            return 0, False
        keys = pygame.key.get_pressed()
        move_direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        return move_direction, keys[pygame.K_SPACE]

    def _sync_audio(self):
        if self.audio is None:
            return
        active_state = self.model.state
        if active_state == GameModel.PAUSED:
            active_state = getattr(self.model, "paused_from", GameModel.PLAYING)
        if active_state == GameModel.BOSS_BATTLE:
            music_state = "boss"
        elif active_state in (GameModel.PLAYING, GameModel.WAVE_COMPLETED, GameModel.UPGRADES):
            music_state = "game"
        else:
            music_state = "menu"
        if music_state != self._music_state or self.model.music_volume != self._music_volume:
            self.audio.set_music(music_state, self.model.music_volume)
            self._music_state = music_state
            self._music_volume = self.model.music_volume
        for event in self.model.sound_events:
            self.audio.play(event, self.model.sfx_volume)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            self.running = self._handle_events()
            move_direction, shooting = self._read_input()
            self.model.update(dt, move_direction, shooting)
            self._sync_audio()
            self.view.draw(self.model)
            pygame.display.flip()
