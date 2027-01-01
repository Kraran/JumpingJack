"""Prepared, localized story paintings; reading never advances the game."""
import time
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import SCALE
from jumpingjack.story_catalog import ROWS,JENNY,JENNY_TITLES
from jumpingjack.startup_intro import skips_intro

class StoryScreens:
    def __init__(self,assets):
        orbit=pg.transform.smoothscale(load_image(assets/'ui/story/orbite-v1.png'),(1920,1080))
        shade=pg.Surface(orbit.get_size(),pg.SRCALPHA)
        for x in range(1130):
            alpha=round((235-140*x/1600)*min(1,(1130-x)/360))
            pg.draw.line(shade,(7,23,31,alpha),(x,0),(x,1080))
        orbit.blit(shade,(0,0))
        helmet=pg.transform.smoothscale(load_image(assets/'ui/story/casque-v1.png'),(1920,1080))
        helmet.blit(shade,(0,0))
        self.backgrounds={'fresque':orbit,'fresque-jenny':orbit,'journal':helmet,'journal-jenny':helmet}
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

    def prepare(self,game):
        language=game.settings.language
        if language==self.language:return
        for image in self.pages.values():game.native_canvas.textures.pop(id(image),None)
        self.language=language;self.bounds=[]
        row=ROWS.get(language,ROWS['fr'])
        jenny=JENNY.get(language,JENNY['fr'])
        self.pages={key:image.copy() for key,image in self.backgrounds.items()}
        for key,story,title in (('fresque',row,row[1]),('fresque-jenny',jenny,JENNY_TITLES.get(language,JENNY_TITLES['fr']))):
            self.fresco(game,self.pages[key],story,title)
        self.journal(game,self.pages['journal'],row)
        self.journal(game,self.pages['journal-jenny'],jenny)
        for key,page in self.pages.items():self.pages[key]=page.convert()
        game.native_canvas.preload(self.pages.values())

    def fresco(self,game,page,row,title):
        from jumpingjack.menu import GOLD,WHITE
        # Preserve the localized word order and inflections on the hero's name.
        if title.startswith('JUMPING '):
            name,caption=title.rsplit(' ',1)
            name_y,caption_y=38,111
        else:
            caption,name=title.split(' JUMPING ')
            name='JUMPING '+name
            name_y,caption_y=91,62

        def line(text,x,y,size,color,serif=False):
            while size>12 and game.font(size,serif).size(text)[0]>(585-x)*SCALE:
                size-=1
            font=game.font(size,serif)
            image=font.render(text,True,color)
            area=image.get_rect(topleft=(round(x*SCALE),round(y*SCALE)))
            limit=pg.Rect(0,0,round(585*SCALE),round(695*SCALE))
            if not limit.contains(area):raise ValueError(f'Story line overflows in {self.language}: {text}')
            page.blit(image,area);self.bounds.append((text,tuple(area),tuple(limit)))

        line(caption,90,caption_y,18,GOLD)
        line(name,86,name_y,55,WHITE,True)
        for size in range(20,12,-1):
            paragraphs=[self.wrap(game.font(size),t,690) for t in row[2:5]]
            motto=self.wrap(game.font(size-2),row[5],590)
            height=sum(map(len,paragraphs))*(size+7)+45+len(motto)*(size+4)
            if height<=445:break
        else:raise ValueError(f'Story fresco overflows in {self.language}')
        y=188
        for paragraph in paragraphs:
            for text in paragraph:
                line(text,90,y,size,WHITE)
                y+=size+7
            y+=15
        for text in motto:
            line(text,90,y,size-2,GOLD)
            y+=size+4
        for i,text in enumerate(self.wrap(game.font(16),row[6],690)):
            line(text,90,650+i*21,16,WHITE)

    def journal(self,game,page,row):
        from jumpingjack.game_help import GOLD,WHITE
        # Keep the story between the help tabs and the permanent navigation bar.
        column=pg.Rect(162,123,734,847)
        def line(text,y,size,color,serif=False):
            while size>12 and game.font(size,serif).size(text)[0]>column.w:size-=1
            image=game.font(size,serif).render(text,True,color)
            area=image.get_rect(topleft=(column.left,round(y*SCALE)))
            if not column.contains(area):raise ValueError(f'Journal overflow in {self.language}: {text}')
            page.blit(image,area);self.bounds.append((text,tuple(area),tuple(column)))

        line(row[7],84,16,GOLD)
        line(row[1],111,32,WHITE,True)
        for size in range(20,13,-1):
            paragraphs=[self.wrap(game.font(size),text,column.w) for text in row[2:5]]
            for paragraph in paragraphs:
                for i in range(len(paragraph)-1):
                    if paragraph[i].endswith(' «'):
                        paragraph[i]=paragraph[i][:-2]
                        paragraph[i+1]='« '+paragraph[i+1]
            motto=self.wrap(game.font(size-2),row[5],560)
            height=3*39+sum(map(len,paragraphs))*(size+5)+len(motto)*(size+4)
            if height<=475:break
        else:raise ValueError(f'Journal overflows in {self.language}')
        y=168
        for heading,paragraph in zip(row[8:11],paragraphs):
            line(heading,y,15,GOLD)
            y+=23
            for text in paragraph:
                line(text,y,size,WHITE)
                y+=size+5
            y+=16
        for text in motto:
            line(text,y,size-2,GOLD)
            y+=size+4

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
