import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
from jumpingjack.main import Game
from jumpingjack.menu import GOLD,WHITE
from jumpingjack.high_scores import HighScores
from jumpingjack.score_layout import cached_image,draw_text,row_rect,columns


class ScoreLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.game=Game(True)
    @classmethod
    def tearDownClass(cls):cls.game.close()
    def setUp(self):
        g=self.game;g.new_game();g.settings.language='fr';g.high_scores=HighScores()

    def test_letters_and_button_ink_are_centered_in_their_actual_rectangles(self):
        g=self.game
        from jumpingjack.name_keyboard import BOXES
        boxes=BOXES
        self.assertEqual(boxes[0].unionall(boxes[1:]).centerx,640)
        self.assertEqual(len(boxes),44)
        for i,box in enumerate(boxes):self.assertEqual(box.collidelist(boxes[i+1:]),-1)
        for letter in 'MIJRW':
            ink=draw_text(g,letter,boxes[1],24,GOLD,'center')
            self.assertLessEqual(abs(ink.centerx-g.canvas.point(boxes[1].center)[0]),1)
            self.assertLessEqual(abs(ink.centery-g.canvas.point(boxes[1].center)[1]),1)
        for page,label in (('highscores','Retour'),('initials','Enregistrer')):
            rect=g.menu.rectangles(page)[0]
            ink=draw_text(g,label,rect,20,GOLD,'center')
            self.assertLessEqual(abs(ink.centery-g.canvas.point(rect.center)[1]),1)

    def test_digits_have_fixed_advances_and_score_grids_share_the_same_right_edge(self):
        g=self.game;cell=columns(row_rect(0))[2]
        narrow,_=cached_image(g,'111 111',18,WHITE,True)
        wide,_=cached_image(g,'888 888',18,WHITE,True)
        self.assertEqual(narrow.get_size(),wide.get_size())
        for text in ('1','950','7 300','31 550','111 111','888 888','1 000 000 000'):
            image,_=cached_image(g,text,18,WHITE,True)
            with patch.object(g.native_canvas,'blit',wraps=g.native_canvas.blit) as blit:
                ink=draw_text(g,text,cell,18,WHITE,'right',True)
            x,_=blit.call_args.args[1]
            self.assertEqual(x+image.get_width(),g.canvas.point(cell.bottomright)[0])
            self.assertLessEqual(abs(ink.centery-g.canvas.point(cell.center)[1]),1)

    def test_headers_and_highlight_share_row_geometry_and_use_correct_case(self):
        g=self.game
        g.high_scores.submit('MJR',31550,7,'game_over',g.run_id);g.score_highlight=g.run_id
        g.enter_menu('highscores');drawn=[]
        def capture(game,text,rect,size,color,align='left',numeric=False):
            ink=draw_text(game,text,rect,size,color,align,numeric)
            drawn.append((text,rect.copy(),ink))
            return ink
        from jumpingjack.gpu_render import draw
        with patch('jumpingjack.menu.score_text',side_effect=capture),patch.object(draw,'rect',wraps=draw.rect) as rectangles:
            g.draw(1,present=False)
        labels=[text for text,_,_ in drawn]
        self.assertIn('NOM',labels);self.assertIn('NIVEAU',labels)
        self.assertNotIn('ABC',labels);self.assertNotIn('Niveau',labels)
        band=next(call.args[2] for call in rectangles.call_args_list if call.args[1]==(65,56,36))
        for text,rect,ink in drawn:
            if text in ('MJR','31 550'):
                self.assertEqual(rect.centery,band.centery)
                self.assertLessEqual(abs(ink.centery-g.canvas.point(band.center)[1]),1)
