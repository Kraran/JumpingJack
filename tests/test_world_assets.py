import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
from jumpingjack import world_assets
from jumpingjack.campaign import PLAYABLE_LEVELS
from jumpingjack.main import Game,STEP


def play(g,frames=6):
    g.state='play'
    for _ in range(frames):g.update(STEP,0,False,False)
    g.draw(1,present=False)


def level(number,frames=6):
    def scenario(g):
        g.new_game();g.start_level(number);play(g,frames)
        # The level exit (temple, castle or city doorway) is drawn with its own sprites.
        ending=g.temple_exit;ending.begin(g.hero)
        for _ in range(60):ending.update(STEP,g.hero)
        g.draw(1,present=False);ending.active=False
        # Pause, level results and Game Over are drawn over the world's scene.
        for state in ('pause','win','game_over'):
            g.state=state;g.draw(1,present=False)
        if number%4==0 and number<20:
            # The map journey to the next world must not need that world yet.
            g.world_journey.begin(number//4-1,number//4);g.state='travel'
            for _ in range(3):g.world_journey.update(1.);g.draw(1,present=False)
    return scenario


def boss(number):
    def scenario(g):
        g.new_game();g.start_level(number);g.state='play';g.enter_sobek();play(g)
    return scenario


def enter_malibu(g):
    from jumpingjack.main import Hero
    g.hero=Hero(31,620);g.hero.grounded=True
    for _ in range(240):
        g.update(STEP,-1,False,False)
        if g.in_malibu:break
    assert g.in_malibu


def secret(number,*steps):
    def scenario(g):
        g.new_game();g.start_level(number);g.state='play'
        for step in steps:step(g);play(g)
    return scenario


SCENARIOS={
    'egypt':[level(n) for n in range(1,5)]+[boss(4),secret(3,Game.enter_secret_cave)],
    'greece':[level(n) for n in range(5,9)]+[boss(8),
              secret(8,Game.enter_secret_olympus,lambda g:g.enter_hades(stage=1),lambda g:g.enter_hades(stage=4)),
              secret(8,Game.enter_secret_olympus,Game.enter_secret_zeus)],
    'bavaria':[level(n) for n in range(9,13)]+[boss(12),secret(12,Game.enter_crypt)],
    'new_york':[level(n) for n in range(13,17)]+[boss(16),secret(13,Game.enter_sewers)],
    'hollywood':[level(n) for n in range(17,21)]+[boss(20),secret(17,enter_malibu)],
}


class WorldAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(headless=True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_every_level_belongs_to_exactly_one_world(self):
        self.assertEqual([world_assets.world_for_level(n) for n in PLAYABLE_LEVELS],
                         [key for key in world_assets.ORDER for _ in range(4)])
        names=[name for world in world_assets.WORLDS for name in world.attributes]
        self.assertEqual(len(names),len(set(names)))

    def test_startup_loads_only_the_core_and_egypt(self):
        g=Game(headless=True)
        try:
            self.assertEqual(g.loaded_worlds,{'egypt'})
            for name,key in world_assets.ATTRIBUTE_WORLD.items():
                self.assertEqual(name in g.__dict__,key=='egypt',name)
        finally:g.close()

    def test_each_world_plays_with_only_its_own_lot_and_the_core(self):
        g=self.g
        for key,scenarios in SCENARIOS.items():
            with self.subTest(world=key):
                g.load_world(key)
                others=[name for name,world in world_assets.ATTRIBUTE_WORLD.items() if world!=key and name in g.__dict__]
                stash={name:g.__dict__.pop(name) for name in others}
                loaded=g.loaded_worlds;g.loaded_worlds={key}
                def refuse(game,world,key=key):raise AssertionError(f'{key} uses the {world} lot')
                try:
                    with patch.object(Game,'load_world',refuse):
                        for scenario in scenarios:scenario(g)
                finally:
                    g.__dict__.update(stash);g.loaded_worlds=loaded

    def test_missing_lot_is_loaded_on_first_use_and_unload_frees_its_textures(self):
        g=self.g
        art=g.bavaria_art
        evicted=[]
        with patch.object(g.native_canvas,'evict',evicted.extend):g.unload_world('bavaria')
        try:
            self.assertNotIn('bavaria_art',g.__dict__);self.assertNotIn('bavaria',g.loaded_worlds)
            self.assertTrue(any(image is art.bridge_water.atlas for image in evicted))
            with patch.object(world_assets,'load',lambda game,key,assets:{'bavaria_art':art}):
                self.assertIs(g.bavaria_art,art)
            self.assertIn('bavaria',g.loaded_worlds)
        finally:
            g.loaded_worlds.discard('bavaria');g.load_world('bavaria')
        self.assertFalse(hasattr(g,'not_a_world_attribute'))


if __name__=='__main__':unittest.main()
