"""Prepared, localized story paintings; reading never advances the game."""
import time
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import SCALE
from jumpingjack.story_catalog import ROWS,JENNY,JENNY_TITLES
from jumpingjack.startup_intro import skips_intro

GOLD=(244,202,119)
WHITE=(249,237,218)


class StoryScreens:
    def __init__(self,assets):
        self.backgrounds={name:load_image(assets/f'ui/story/{name}-v1.png').convert()
                          for name in ('fresque','fresque-jenny','journal','journal-jenny')}
        if any(image.get_size()!=(1920,1080) for image in self.backgrounds.values()):
            raise ValueError('Story paintings must be prepared in native Full HD')
        self.pages={};self.language=None;self.bounds=[]

    @staticmethod
    def wrap(font,text,width):
        lines=[];line=''
        for word in text.split():
            candidate=(line+' '+word).strip()
            if line and font.size(candidate)[0]>width:lines.append(line);line=word
            else:line=candidate
        if line:lines.append(line)
        return lines

    def block(self,game,page,text,rectangle,size=20,color=WHITE,center=False):
        rect=pg.Rect(*(round(value*SCALE) for value in rectangle))
        for candidate in range(size,12,-1):
            font=game.font(candidate,True)
            lines=self.wrap(font,text,rect.w)
            step=font.get_linesize()+round(3*SCALE)
            if len(lines)*step<=rect.h and all(font.size(line)[0]<=rect.w for line in lines):break
        else:raise ValueError(f'Story text overflows in {self.language}: {text}')
        y=rect.y+(rect.h-len(lines)*step)//2 if center else rect.y
        for line in lines:
            image=font.render(line,True,color)
            area=image.get_rect(midtop=(rect.centerx,y)) if center else image.get_rect(topleft=(rect.x,y))
            if not rect.contains(area):raise ValueError(f'Story line outside its frame: {line}')
            page.blit(image,area);self.bounds.append((text,tuple(area),tuple(rect)))
            y+=step

    def prepare(self,game):
        language=game.settings.language
        if language==self.language:return
        for image in self.pages.values():game.native_canvas.textures.pop(id(image),None)
        self.language=language;self.bounds=[]
        row=ROWS.get(language,ROWS['fr'])
        jenny=JENNY.get(language,JENNY['fr'])
        self.pages={key:image.copy() for key,image in self.backgrounds.items()}
        self.fresco(game,self.pages['fresque'],row,row[1])
        self.fresco(game,self.pages['fresque-jenny'],jenny,JENNY_TITLES.get(language,JENNY_TITLES['fr']),435)
        self.journal(game,self.pages['journal'],row)
        self.journal(game,self.pages['journal-jenny'],jenny)
        game.native_canvas.preload(self.pages.values())

    def fresco(self,game,page,row,title,width=470):
        self.block(game,page,title,(125,29,1030,64),44,GOLD,True)
        # Fit the complete narrative as a single block with clear paragraph gaps.
        body=pg.Rect(70,170,width,365)
        for size in range(21,12,-1):
            font=game.font(size,True);step=(font.get_linesize()+round(3*SCALE))/SCALE
            heights=[len(self.wrap(font,text,round(body.w*SCALE)))*step for text in row[2:5]]
            if sum(heights)+24<=body.h:break
        else:raise ValueError(f'Story fresco overflows in {self.language}')
        y=body.y
        for text,height in zip(row[2:5],heights):
            self.block(game,page,text,(body.x,y,body.w,height+1),size);y+=height+12
        self.block(game,page,row[5],(160,597,960,44),21,GOLD,True)
        self.block(game,page,row[6],(180,657,920,30),17,WHITE,True)

    def journal(self,game,page,row):
        self.block(game,page,row[1],(125,66,1030,54),38,GOLD,True)
        self.block(game,page,row[7],(267,157,353,32),21,GOLD,True)
        for text,rect in zip(row[2:5],((270,198,350,108),(90,321,530,67),(90,393,530,49))):
            self.block(game,page,text,rect,18)
        for text,x in zip(row[8:11],(90,266,442)):
            self.block(game,page,text,(x,514,172,26),15,GOLD,True)
        self.block(game,page,row[5],(160,603,960,44),21,GOLD,True)

    def draw(self,game,journal=False):
        key='journal' if journal else 'fresque'
        if getattr(game,'character','jack')=='jenny':key+='-jenny'
        game.canvas.blit_native(self.pages[key],(0,0))

    def play(self,game,observer=None):
        """Startup-only, no timeout: allow everyone to read at their own pace."""
        clock=pg.time.Clock();focused=True
        try:
            while not game.quit_requested:
                for event in pg.event.get():
                    if event.type==pg.QUIT:game.quit_requested=True;return 'quit'
                    if event.type==pg.KEYDOWN and game.bindings.key('capture',event.key):
                        if not getattr(event,'repeat',False):game.screenshots.request()
                    elif event.type==pg.KEYDOWN and game.bindings.key('fullscreen',event.key):
                        if not getattr(event,'repeat',False):game.toggle_fullscreen()
                    elif skips_intro(event):return 'skipped'
                    elif event.type in (pg.JOYDEVICEADDED,pg.JOYDEVICEREMOVED,
                                        pg.CONTROLLERDEVICEADDED,pg.CONTROLLERDEVICEREMOVED):game.gamepads.refresh()
                    elif event.type in (pg.WINDOWMOVED,pg.WINDOWSIZECHANGED):game.refresh_display_status()
                    elif event.type==pg.WINDOWFOCUSLOST:focused=False
                    elif event.type==pg.WINDOWFOCUSGAINED:focused=True
                pad=game.gamepads.poll();game.pad=pad
                if focused and any((pad.confirm_pressed,pad.jump_pressed,pad.start_pressed,
                                    pad.cancel_pressed,pad.back_pressed,pad.fire_pressed,pad.sound_pressed)):
                    return 'skipped'
                game.sync_menu_music()
                game.native_canvas.begin();self.draw(game)
                game.present_frame(time.perf_counter())
                if observer is not None:observer(self)
                clock.tick(60 if focused else 15)
            return 'quit'
        finally:
            # Consume the input edge; holding a button must not activate Play next.
            game.pad=game.gamepads.poll()
            game.attract.wake();game.last_present=None
            game.frame_intervals.clear();game.submission_times.clear()


def play_startup(game,frames=0):
    """Run video → fresco → menu once, only on the ordinary interactive launch."""
    if getattr(game,'startup_presented',False):return
    game.startup_presented=True
    if game.state=='title' and game.level_id==1 and not frames and not game.headless:
        game.startup_intro.play(game)
        if not game.quit_requested:game.story_art.play(game)
    else:game.startup_intro.close(game.native_canvas)
