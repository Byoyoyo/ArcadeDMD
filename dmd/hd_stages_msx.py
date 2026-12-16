"""Metal Slug X takes the places of Metal Slug 2; its mission 5 is the same tunnels in a dark red light.
/ Metal Slug X reprend les lieux de Metal Slug 2 ; sa mission 5 est le même souterrain dans une lumière rouge sombre."""
from .hd_real import MOODS
from .hd_places import grading, light
from . import hd_stages_ms2 as M2

light("msx_red", "tunnel", sky=[(0.0, (14, 6, 8)), (1.0, (30, 12, 14))], haze=(40, 16, 16), dust=(255, 190, 170), wall=(0.36, 0.22, 0.22), lampc=(255, 210, 196),
      lampglow=(255, 110, 80), sunc=(255, 220, 200), shadow=(110, 84, 90), grade=grading(108, 1.24, (1.06, 4), (0.92, 0), (0.90, 2)))


def red_tunnels(W, H, s, seed=135):
    return M2.tunnels(W, H, s, seed, MOODS["msx_red"])


PLACES = {"msx_tunnel": red_tunnels}
