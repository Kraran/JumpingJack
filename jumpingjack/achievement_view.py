"""Native 1920 × 1080 achievement board, prepared on entry and on page changes."""
import pygame as pg
from jumpingjack.pad_prompts import render_prompt
from jumpingjack.achievements import Achievements,COUNTERS,TIERS,DURATION
from jumpingjack.achievement_catalog import Copy,GROUPS,ICONS
from jumpingjack.image_loading import load_image
from jumpingjack.savegame import SLOT_COUNT

GOLD=(248,204,128)
WHITE=(252,241,213)
MUTED=(177,202,202)
TEAL=(140,223,198)
BORDER=(151,116,65)
MEDALS=((229,155,102),(203,216,232),(255,210,117),(135,230,255))
ROWS=[pg.Rect(62+899*(i//7),278+76*(i%7),859,76) for i in range(14)]
RANKS=[pg.Rect(62+i*452,872,438,124) for i in range(4)]
BACK=pg.Rect(1600,1005,240,46)
SWITCH=pg.Rect(59,1005,260,46)
CLOSE=pg.Rect(1570,112,68,64)


def text(game,surface,value,x,y,size,color=WHITE,*,align='left',serif=False,width=1000):
    font=game.menu.achievements.font(size,serif)
    while size>12 and font.size(value)[0]>width:
        size-=1;font=game.menu.achievements.font(size,serif)
    image=render_prompt(font,value,color)
    surface.blit(image,image.get_rect(**{dict(left='midleft',center='center',right='midright')[align]:(x,y)}))


def bar(surface,x,y,width,value,color):
    pg.draw.rect(surface,(3,16,24),(x,y,width,9),border_radius=4)
    if value:pg.draw.rect(surface,color,(x,y,round(width*min(value,1)),9),border_radius=4)


def lock(surface,x,y):
    pg.draw.circle(surface,MUTED,(x,y-4),7,2)
    pg.draw.rect(surface,(9,33,43),(x-10,y-2,20,14),border_radius=3)
    pg.draw.rect(surface,MUTED,(x-10,y-2,20,14),2,border_radius=3)
    pg.draw.circle(surface,MUTED,(x,y+5),2)


def badge(sheet,index):
    # The two original sheets share the same four rows of circular seals.
    cx=(166,471,778,1084)[index%4];cy=(164,470,776,1082)[index//4]
    image=sheet.subsurface((cx-143,cy-143,286,286)).convert_alpha()
    mask=pg.Surface((286,286),pg.SRCALPHA)
    pg.draw.circle(mask,'white',(143,143),143)
    image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    return image


def panel(surface,rect,color):
    pg.draw.rect(surface,color,rect,border_radius=14)
    pg.draw.rect(surface,BORDER,rect,2,border_radius=14)


class AchievementView:
    def font(self,size,serif):
        key=size,serif
        if key not in self.fonts:
            name='DejaVuSerif.ttf' if serif else 'DejaVuSans.ttf'
            self.fonts[key]=pg.font.Font(str(self.font_folder/name),size)
        return self.fonts[key]

    def __init__(self,assets,portraits):
        self.font_folder=assets/'fonts'
        self.fonts={}
        folder=assets/'ui/achievements'
        self.backdrop=pg.Surface((1920,1080)).convert()
        self.backdrop.fill((6,25,36))
        sky=pg.transform.smoothscale(load_image(folder/'panorama.png').convert(),(1920,640))
        self.backdrop.blit(sky,(0,0),(0,169,1920,217))
        shade=pg.Surface((1920,217),pg.SRCALPHA)
        for x in range(1920):
            a=abs(x-960)/960
            pg.draw.line(shade,(3,19,32,round(46+149*min(1,a*1.35)**4+130*max(0,1-2.6*a))),(x,0),(x,216))
        self.backdrop.blit(shade,(0,0))
        for y in range(217):pg.draw.line(shade,(6,25,36,round(255*(y/216)**3)),(0,y),(1919,y))
        self.backdrop.blit(shade,(0,0))
        for pad in (15,20):pg.draw.rect(self.backdrop,BORDER,(pad,pad,1920-pad*2,1080-pad*2),2,border_radius=24)
        self.faces={}
        for name,pic in portraits.items():
            face=pg.Surface((120,120),pg.SRCALPHA)
            face.fill((66,53,42))
            thumb=pg.transform.smoothscale(pic,(round(pic.get_width()*327/pic.get_height()),327))
            face.blit(thumb,(-68,4))
            mask=pg.Surface(face.get_size(),pg.SRCALPHA)
            pg.draw.circle(mask,'white',(60,60),60)
            face.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            pg.draw.circle(face,GOLD,(60,60),60,3)
            self.faces[name]=face
        self.icons={}
        for sheet_no,filename in enumerate(('seals.png','quests.png')):
            sheet=load_image(folder/filename)
            for i in range(16):
                pic=badge(sheet,i)
                key=16*sheet_no+i
                for size in (56,86):
                    self.icons[key,size]=pg.transform.smoothscale(pic,(size,size))
                dim=self.icons[key,56].copy()
                dim.fill((118,130,140),special_flags=pg.BLEND_RGB_MULT)
                self.icons[key,0]=dim
        self.board=None;self.toast=None;self.entries=[];self.detail=None
        self.origin='pause';self.index=0;self.slot=None

    def prepare(self,game):
        self.copy=Copy(game.settings.language)
        if self.toast is not None:game.native_canvas.evict([self.toast])
        self.toast=pg.Surface((3*536,12*100),pg.SRCALPHA).convert_alpha()
        for key in range(36):
            x=key%3*536;y=key//3*100
            panel(self.toast,(x+1,y+1,534,98),(6,30,39,247))
            icon,name=self.copy.reward(key)
            self.toast.blit(self.icons[icon,86],(x+10,y+7))
            text(game,self.toast,self.copy.tr('HAUT FAIT OBTENU','ACHIEVEMENT UNLOCKED'),x+112,y+29,18,GOLD)
            text(game,self.toast,name,x+112,y+64,24,serif=True,width=405)
        game.native_canvas.preload([self.toast])

    def notify(self,game):
        progress=game.achievements
        if not progress.pending or not progress.age or game.state not in ('play','win'):return
        key=progress.pending[0]
        t=min(1.,progress.age/.37,(DURATION-progress.age)/.42)
        ease=1-(1-t)**3
        x=round(1920-566*ease)
        y=105 if game.state=='play' else 26
        game.native_canvas.blit_faded(self.toast,(x,y),(key%3*536,key//3*100,536,100),255*ease)

    def open(self,game,slot=None):
        self.origin=game.state;self.slot=slot;self.detail=None;self.index=0
        self.entries=[]
        def saved(run):
            return (Achievements.from_run(run),run.get('player'),run.get('character','jack'),run.get('cycle',1),run['level'])
        if slot is None:
            current=(game.achievements,game.player,game.character,game.cycle,game.level_id)
            session=game.hotseat
            if session:
                for i,run in enumerate(session.runs):
                    if i==session.active:
                        self.index=len(self.entries);self.entries.append(current)
                    elif run:self.entries.append(saved(run))
            else:self.entries.append(current)
        else:
            data=game.menu.slots[slot].data
            session=data.get('hotseat')
            if session:
                for i,run in enumerate(session['runs']):
                    if i==session['active']:self.index=len(self.entries)
                    if run:self.entries.append(saved(run))
            else:
                self.entries.append(saved(data))
                if 'duo' in data:self.entries.append(saved(data['duo']['jenny']))
        game.menu.selected['achievements']=0
        self.build(game)
        game.enter_menu('achievements')

    def rectangles(self):
        if self.detail is not None:return [CLOSE]
        return ROWS+RANKS+[BACK]+([SWITCH] if len(self.entries)>1 else [])

    def move(self,i,dx,dy):
        if self.detail is not None:return 0
        if i<14:
            if dx:return i%7+(7 if dx>0 else 0)
            if dy>0 and i%7==6:return 14 if i==6 else 16
            return i if dy<0 and i%7==0 else i+dy
        if i<18:
            if dx:return min(17,max(14,i+dx))
            if dy<0:return 6 if i<16 else 13
            return 19 if len(self.entries)>1 and i<16 else 18
        if dx and len(self.entries)>1:return 19 if dx<0 else 18
        return 14 if i==19 else 17

    def action(self,game,action):
        page='achievements';i=game.menu.selected[page]
        if action in ('left','right'):
            game.menu.selected[page]=self.move(i,1 if action=='right' else -1,0)
        elif action in ('activate','back','medals'):
            if self.detail is not None:
                game.menu.selected[page]=self.previous;self.detail=None
            elif action=='back' or i==18 and action=='activate':
                self.entries=[]
                game.enter_menu(self.origin);return
            elif i==19 and action=='activate':self.index=1-self.index
            else:
                self.previous=i
                self.detail=14 if action=='medals' else i
                game.menu.selected[page]=0
            self.build(game)

    def draw(self,game):
        if not self.entries:return
        if self.style!=game.bindings.style:self.build(game)
        game.native_canvas.blit(self.board,(0,0))
        rect=self.rectangles()[game.menu.selected['achievements']]
        game.native_canvas.rect(GOLD,rect.inflate(-4,-4),2)

    def build(self,game):
        if self.board is not None:game.native_canvas.evict([self.board])
        self.style=game.bindings.style
        self.back_hint=game.bindings.pair('cancel',game.settings.language)+'   '+self.copy.tr('Retour','Back')
        s=self.board=self.backdrop.copy()
        p,player,hero,cycle,level=self.entries[self.index]
        tr=self.copy.tr
        s.blit(self.faces[hero],(69,46))
        slot=tr('EN COURS','IN PROGRESS') if self.slot is None else tr('PARTIE','SLOT')+f' {self.slot+1:02}'
        if self.slot==SLOT_COUNT:slot='AUTO'
        text(game,s,f'{player or "—"}  ·  {slot}',211,69,19,GOLD)
        text(game,s,tr('Capitaine ','Captain ')+hero.title(),211,107,31,serif=True)
        text(game,s,f'Cycle {cycle}   ◆   '+tr('Niveau','Level')+f' {level:02}',211,144,20)
        text(game,s,tr('HAUTS FAITS','ACHIEVEMENTS'),960,99,66,align='center',serif=True)
        text(game,s,tr('PROGRESSION','PROGRESS'),1840,67,19,GOLD,align='right')
        text(game,s,f'{len(p.earned)} / 36',1840,114,48,align='right',serif=True)
        bar(s,1530,150,310,len(p.earned)/36,GOLD)
        for col,(label,keys) in enumerate(((tr('Les passages secrets','Secret passages'),range(13)),
                                           (tr('Les défis héroïques','Heroic challenges'),range(13,20)))):
            x=61+899*col
            panel(s,(x,217,861,594),(9,34,44))
            pg.draw.rect(s,(19,63,70),(x+2,219,857,57),border_top_left_radius=12,border_top_right_radius=12)
            text(game,s,'◆',x+27,246,18,GOLD)
            text(game,s,label,x+60,246,29,GOLD,serif=True)
            text(game,s,f'{sum(k in p.earned for k in keys)} / {len(keys)}',x+829,246,20,GOLD,align='right')
        for i,rect in enumerate(ROWS):
            group=GROUPS[i] if i<7 else (i+6,)
            self.row(game,p,i,rect,group)
        text(game,s,tr('MÉDAILLES DE LA PARTIE','RUN MEDALS'),960,841,27,GOLD,align='center',serif=True)
        for x in (100,1210):pg.draw.line(s,BORDER,(x,841),(x+610,841))
        for i,rect in enumerate(RANKS):self.rank(game,p,i,rect)
        confirm=game.bindings.pair('confirm',game.settings.language)
        hint=tr(f'← ↑ ↓ →   Parcourir       {confirm}   Détails       M   Paliers',
                f'← ↑ ↓ →   Browse       {confirm}   Details       M   Ranks')
        text(game,s,hint,960,1028,19,MUTED,align='center')
        text(game,s,self.back_hint,BACK.centerx,BACK.centery,19,GOLD,align='center',width=BACK.w-12)
        if len(self.entries)>1:
            text(game,s,tr('Changer de joueur','Switch player'),SWITCH.centerx,SWITCH.centery,19,GOLD,align='center')
        if self.detail is not None:self.dialog(game,p)
        game.native_canvas.preload([s])

    def icon(self,p,key):
        # A first encounter with Hades must not display Zeus's lightning.
        return 2 if key==18 and (p.seen>>12)==2 else ICONS[key]

    def label(self,p,key):
        tr=self.copy.tr
        if key==18 and p.seen>>12!=3:
            name='Zeus' if p.seen&(1<<12) else tr('Hadès','Hades')
            return name,tr('Vaincre ','Defeat ')+name
        if key==5 and not p.seen&(1<<13):
            return self.copy.entries[key][0],tr('La tour du Tartare','The tower of Tartarus')
        return self.copy.entries[key]

    def row(self,game,p,i,rect,group):
        s=self.board;x=rect.x;y=rect.centery
        if i%7==6:pg.draw.rect(s,(37,49,44),rect.inflate(-4,-4),border_radius=8)
        pg.draw.line(s,(37,64,69),(x+8,rect.y),(rect.right-8,rect.y))
        if not any(p.visible(k) for k in group):
            lock(s,x+55,y);return
        key=group[0];won=all(k in p.earned for k in group)
        icon=self.icon(p,key);name,task=self.label(p,key)
        value=''
        if len(group)>1:
            icon=2 if key==2 else 4
            name,task=self.copy.entries[20 if key==2 else 21]
            value=f'{sum(k in p.earned for k in group)} / 4'
        if key==12:value=f'{len(p.earned.intersection(range(12)))} / 12'
        if key==18:value=f'{p.gods.bit_count()} / 2'
        s.blit(self.icons[icon,56 if won or value else 0],(x+26,y-28))
        text(game,s,name,x+103,y-13,25,GOLD if i%7==6 else WHITE,serif=True,width=597)
        text(game,s,task,x+103,y+16,18,MUTED,width=603)
        if won or value:
            status=value or self.copy.tr('Acquis','Earned')
            text(game,s,status+('  ✓' if won else '  ›'),rect.right-26,y,20,TEAL if won else GOLD,align='right')
        else:lock(s,rect.right-40,y)

    def rank(self,game,p,i,rect):
        s=self.board;tr=self.copy.tr
        panel(s,rect,(12,41,53))
        n=p.counts[COUNTERS[i]]
        tier=sum(n>=goal for goal in TIERS[i])-1
        color=MEDALS[max(0,tier)] if tier>=0 else MUTED
        goal=TIERS[i][min(3,tier+1)]
        x=rect.x+121;y=rect.centery
        s.blit(self.icons[12+tier if tier>=0 else 28+i,86],(rect.x+18,y-43))
        text(game,s,self.copy.stats[i],x,y-29,23,serif=True,width=292)
        text(game,s,self.copy.ranks[tier] if tier>=0 else tr('À gagner','Unranked'),x,y+6,18,color)
        text(game,s,f'{n} / {goal}' if tier<3 else f'{n} ✓',rect.right-20,y+6,18,align='right')
        bar(s,x,y+28,rect.right-x-20,n/goal,color)

    def dialog(self,game,p):
        s=self.board;tr=self.copy.tr
        s.fill((49,57,65),special_flags=pg.BLEND_RGB_MULT)
        panel(s,(260,100,1400,880),(7,32,43))
        text(game,s,'×',CLOSE.centerx,CLOSE.centery,40,GOLD,align='center')
        def center(value,y,size=25,color=WHITE):
            text(game,s,value,960,y,size,color,align='center',serif=True,width=1220)
        if self.detail<7:
            center(tr('Les passages secrets','Secret passages'),194,43,GOLD)
            for k in range(12):
                x=318+663*(k%2);y=318+96*(k//2)
                pg.draw.line(s,(52,79,80),(x,y+45),(x+610,y+45))
                if not p.visible(k):lock(s,x+32,y);continue
                name,task=self.label(p,k)
                won=k in p.earned
                s.blit(self.icons[ICONS[k],56 if won else 0],(x+4,y-28))
                text(game,s,name,x+80,y-14,24,TEAL if won else WHITE,serif=True,width=470)
                text(game,s,task,x+80,y+16,17,MUTED,width=480)
                if won:text(game,s,'✓',x+570,y,24,TEAL)
                else:lock(s,x+579,y)
            if p.visible(12):center(self.copy.entries[12][0]+f'   ·   {len(p.earned.intersection(range(12)))} / 12',882,25,GOLD)
        elif self.detail>=14:
            center(tr('Les quatre paliers','Medal ranks'),201,43,GOLD)
            for i,name in enumerate(self.copy.ranks):
                x=825+i*177
                s.blit(self.icons[12+i,86],(x-43,282))
                text(game,s,name,x,404,24,MEDALS[i],align='center',serif=True)
            text(game,s,'Total',1533,404,22,GOLD,align='center')
            for i,key in enumerate(COUNTERS):
                n=p.counts[key];y=490+i*88
                text(game,s,self.copy.stats[i],337,y,23,serif=True,width=365)
                for j,goal in enumerate(TIERS[i]):
                    text(game,s,str(goal)+(' ✓' if n>=goal else ''),825+j*177,y,23,TEAL if n>=goal else MUTED,align='center')
                text(game,s,str(n),1533,y,23,align='center')
                pg.draw.line(s,(55,80,81),(334,y+41),(1586,y+41))
            center(tr('Chaque palier compte. Les compteurs se cumulent d’un cycle à l’autre.',
                      'Every rank counts. Progress carries over between cycles.'),862,23)
        else:
            key=self.detail+6
            if p.visible(key):
                name,task=self.label(p,key)
                s.blit(self.icons[self.icon(p,key),86],(917,275))
                center(name,433,44,GOLD);center(task,526,28)
                if key==18:
                    for j,god in enumerate(('Zeus',tr('Hadès','Hades'))):
                        if p.seen&(1<<(12+j)):center(god+('  ✓' if p.gods&(1<<j) else ''),613+j*57,26,TEAL)
                else:
                    center(tr('Les morts dans les niveaux secrets comptent aussi.',
                              'Deaths in secret levels count too.'),616,23,MUTED)
                    center(tr('Acquis','Earned') if key in p.earned else tr('À débloquer','Locked'),722,26,TEAL)
            else:lock(s,960,500)
        center(self.back_hint,937,19,MUTED)
