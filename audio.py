import array
import math

import pygame


class GameAudio:
    SAMPLE_RATE = 22050

    def __init__(self):
        self.enabled = False
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=self.SAMPLE_RATE, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(8)
        except pygame.error as error:
            print(f"Audio is unavailable: {error}")
            return

        self.enabled = True
        self.music_channel = pygame.mixer.Channel(0)
        self.sfx_channel = pygame.mixer.Channel(1)
        self.sounds = {
            "shoot": self._tone(660, 0.07, 0.18),
            "explosion": self._tone(105, 0.18, 0.5, True),
            "powerup": self._tone(880, 0.14, 0.2),
            "menu": self._tone(440, 0.06, 0.12),
        }
        self.music = {
            name: self._music(notes)
            for name, notes in {
                "menu": (220, 277, 330, 277),
                "game": (165, 196, 220, 196),
                "boss": (110, 147, 165, 147),
            }.items()
        }
        self.current_music = None

    def _tone(self, frequency, duration, volume, noise=False):
        sample_count = int(self.SAMPLE_RATE * duration)
        samples = array.array("h")
        for index in range(sample_count):
            progress = index / sample_count
            envelope = min(1.0, progress * 18) * (1 - progress) ** 1.5
            if noise:
                value = math.sin(index * 0.13) * math.sin(index * 0.019)
            else:
                value = math.sin(2 * math.pi * frequency * index / self.SAMPLE_RATE)
            samples.append(round(32767 * volume * envelope * value))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _music(self, notes):
        samples = array.array("h")
        note_length = self.SAMPLE_RATE // 2
        for note_index, frequency in enumerate(notes * 2):
            for index in range(note_length):
                envelope = 0.18 * min(1, index / 1800) * max(0.1, 1 - index / note_length)
                tone = math.sin(2 * math.pi * frequency * index / self.SAMPLE_RATE)
                bass = math.sin(2 * math.pi * frequency / 2 * index / self.SAMPLE_RATE) * 0.35
                samples.append(round(32767 * envelope * (tone + bass) / 1.35))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def set_music(self, name, volume):
        if not self.enabled:
            return
        self.music_channel.set_volume(volume * 0.45)
        if self.current_music != name or not self.music_channel.get_busy():
            self.music_channel.play(self.music[name], loops=-1)
            self.current_music = name

    def play(self, event, volume):
        if self.enabled and event in self.sounds:
            self.sfx_channel.set_volume(volume)
            self.sfx_channel.play(self.sounds[event])
