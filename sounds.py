import math
import struct
import pygame


def _make_sound(sample_rate, samples):
    """Create a pygame Sound from raw 16-bit mono samples."""
    raw = b"".join(struct.pack("<h", max(-32767, min(32767, int(s)))) for s in samples)
    sound = pygame.mixer.Sound(buffer=raw)
    return sound


def _sine_wave(freq, duration, sample_rate=22050, volume=0.3):
    n = int(sample_rate * duration)
    return [
        volume * 32767 * math.sin(2 * math.pi * freq * i / sample_rate)
        for i in range(n)
    ]


def _sweep(f_start, f_end, duration, sample_rate=22050, volume=0.3):
    n = int(sample_rate * duration)
    samples = []
    for i in range(n):
        t = i / n
        freq = f_start + (f_end - f_start) * t
        samples.append(volume * 32767 * math.sin(2 * math.pi * freq * i / sample_rate))
    return samples


def create_sounds():
    """Generate all game sounds programmatically."""
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

    sr = 22050

    # Eat: rising chirp 400->800Hz, 80ms
    eat = _make_sound(sr, _sweep(400, 800, 0.08, sr, 0.25))

    # Bonus: C5-E5-G5 arpeggio, 50ms each
    bonus_samples = []
    for freq in [523, 659, 784]:
        bonus_samples.extend(_sine_wave(freq, 0.05, sr, 0.25))
    bonus = _make_sound(sr, bonus_samples)

    # Death: descending 400->100Hz, 200ms
    death = _make_sound(sr, _sweep(400, 100, 0.2, sr, 0.3))

    # Menu select: 600Hz blip, 50ms
    menu_select = _make_sound(sr, _sine_wave(600, 0.05, sr, 0.2))

    return {
        "eat": eat,
        "bonus": bonus,
        "death": death,
        "menu_select": menu_select,
    }
