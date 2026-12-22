"""Hero movement and collisions on the fixed 120 Hz simulation step."""
from __future__ import annotations
import pygame as pg
from jumpingjack.hero_animation import landing_clip,LAND_DURATIONS,DROP_TIME,DROP_RELEASE,CROUCH_TIME
from jumpingjack.spikes import upward_contact
from jumpingjack.terrain import DuneGround,rock_span


class Hero:
    def __init__(self, x=160, y=620):
        self.x, self.y = float(x), float(y)
        self.px, self.py = self.x, self.y
        self.vx = self.vy = 0.
        self.face = 1
        self.grounded = False
        self.coyote = self.buffer = 0.
        self.floating = False
        self.impact_vy = 0.
        self.landed_gliding = False
        self.fall_origin_y = self.y
        self.landed_height = 0.
        self.landing_kind = 'land'
        self.landing_variant=0
        self.recovery = 0.
        self.drop_elapsed = None
        self.drop_support = None
        self.ignored_platform = None
        self.drop_jump_latched = False
        self.crouch=self.previous_crouch=0.
        self.glide_locked=False
        self.spike_hit=False
        self.landing_surface=None
        self.bump=self.head_bump=False;self.bump_cooldown=0.;self.contacts=set()

    @property
    def body_height(self):return round(54-22*self.crouch)

    @property
    def rect(self):
        return pg.Rect(round(self.x-15), round(self.y-self.body_height), 30, self.body_height)

    def update(self, dt, axis, held, pressed, platforms, drop=False,allow_glide=True,down=False):
        terrain=tuple(p for p in platforms if isinstance(p,DuneGround))
        if terrain:platforms=tuple(p for p in platforms if not isinstance(p,DuneGround))
        old_contacts=self.contacts;self.contacts=set();self.bump=self.head_bump=False
        self.spike_hit=False
        self.landing_surface=None
        self.bump_cooldown=max(0.,self.bump_cooldown-dt)
        def contact(platform,side):
            key=(id(platform),side);self.contacts.add(key)
            if key not in old_contacts:
                self.bump=True
                if side=='bottom' and self.bump_cooldown<=0:
                    self.head_bump=True;self.bump_cooldown=.12
        self.previous_crouch=self.crouch
        self.impact_vy = 0.
        self.landed_gliding = False
        self.landed_height = 0.
        if not held:self.drop_jump_latched=False
        if drop and pressed and self.grounded and self.recovery<=0 and self.drop_elapsed is None:
            pressed=False;self.buffer=0.
            support=next((p for p in platforms if not p.ground and abs(self.y-p.y)<=1
                          and self.x+13>p.x and self.x-13<p.x+p.w),None)
            if support is not None:
                self.drop_support=support;self.drop_elapsed=0.
                self.drop_jump_latched=True
        if self.drop_elapsed is not None:
            self.crouch=self.previous_crouch=0.
            self.drop_elapsed+=dt
            if self.drop_elapsed<DROP_RELEASE-1e-9:
                self.px,self.py=self.x,self.y
                self.vx=self.vy=0.;self.coyote=self.buffer=0.;self.floating=False
                return
            if self.drop_support is not None:
                self.ignored_platform=self.drop_support;self.drop_support=None
                self.grounded=False;self.vy=140.;self.fall_origin_y=self.y
                self.coyote=self.buffer=0.
            held=False;pressed=False
            if self.drop_elapsed>=DROP_TIME-1e-9:self.drop_elapsed=None
        if self.drop_jump_latched:
            held=False;pressed=False;self.buffer=0.
        if self.ignored_platform is not None:
            p=self.ignored_platform
            if (self.y-self.body_height>=p.y+p.h or self.x+15<=p.x or self.x-15>=p.x+p.w
                    or (self.drop_elapsed is None and self.y<=p.y)):
                self.ignored_platform=None
        was_grounded = self.grounded
        # Measure the uninterrupted descent from its apex, resetting after glide.
        if self.grounded or self.floating:self.fall_origin_y = self.y
        self.fall_origin_y = min(self.fall_origin_y,self.y)
        if self.recovery>0:
            self.recovery=max(0.,self.recovery-dt)
            if self.recovery<1e-9:self.recovery=0.
            axis=0;held=False;pressed=False
            self.vx=0.;self.buffer=0.;self.coyote=0.
        target_crouch=bool(down and self.grounded and self.recovery<=0 and self.drop_elapsed is None)
        if not self.grounded or self.recovery>0:
            self.crouch=self.previous_crouch=0.
        elif target_crouch:self.crouch=min(1.,self.crouch+dt/CROUCH_TIME)
        else:self.crouch=max(0.,self.crouch-dt/CROUCH_TIME)
        # Do not grow the body through a ceiling when standing from a crouch.
        old_height=round(54-22*self.previous_crouch)
        if self.body_height>old_height:
            for p in platforms:
                if (p is not self.ignored_platform and self.x+15>p.x and self.x-15<p.x+p.w
                        and self.y-old_height>=p.y+p.h-.001 and self.y-self.body_height<p.y+p.h):
                    self.crouch=max(self.crouch,(54-(self.y-p.y-p.h))/22)
        if self.crouch>0:
            if axis:self.face=1 if axis>0 else -1
            axis=0;self.vx=0.
        self.px, self.py = self.x, self.y
        self.coyote = .10 if self.grounded else max(0, self.coyote-dt)
        self.buffer = .12 if pressed else max(0, self.buffer-dt)
        target = axis*340
        accel = 2400 if self.grounded else 1750
        self.vx += max(-accel*dt, min(accel*dt, target-self.vx))
        if axis: self.face = 1 if axis>0 else -1
        can_stand=not any(p is not self.ignored_platform and self.x+15>p.x and self.x-15<p.x+p.w
                          and self.y-self.body_height>=p.y+p.h-.001 and self.y-54<p.y+p.h<=self.y
                          for p in platforms)
        if self.buffer and self.coyote and can_stand:
            self.crouch=self.previous_crouch=0.
            self.vy = -790
            self.grounded = False
            self.coyote = self.buffer = 0
        elif pressed and not self.grounded and not self.glide_locked:
            # A new press brakes ascent/descent, like the reference's aerial control.
            self.vy = max(0, self.vy*.12)
        self.floating = held and self.vy >= 0 and not self.grounded and allow_glide and not self.glide_locked
        gravity = 340 if self.floating else 1550
        self.vy = min(105 if self.floating else 950, self.vy+gravity*dt)
        old_x=self.x
        destination=max(16,self.x+self.vx*dt)
        side_hit=None
        for p in platforms:
            if p is self.ignored_platform or self.y<=p.y or self.y-self.body_height>=p.y+p.h:continue
            if getattr(p,'kind',None)=='rock':
                # The sides widen below the ledge. Slide outwards on a missed landing.
                left,right=rock_span(p,self.y+max(0,self.vy*dt))
                if left-15<destination<right+15:
                    if old_x<(left+right)/2:
                        destination=left-15
                        if self.vx>0:side_hit=p
                    else:
                        destination=right+15
                        if self.vx<0:side_hit=p
                continue
            if self.vx>0 and old_x+15<=p.x+.001 and destination+15>=p.x:
                if side_hit is None or p.x-15<destination:destination=p.x-15;side_hit=p
            elif self.vx<0 and old_x-15>=p.x+p.w-.001 and destination-15<=p.x+p.w:
                if side_hit is None or p.x+p.w+15>destination:destination=p.x+p.w+15;side_hit=p
        self.x=destination
        if side_hit is not None:
            contact(side_hit,'left' if self.vx>0 else 'right');self.vx=0.
            if self.floating:
                self.glide_locked=True;self.floating=False;self.coyote=self.buffer=0.
                self.vy=min(950,self.vy+(1550-340)*dt)
        old_bottom = self.y
        old_top=self.y-self.body_height
        self.y += self.vy*dt
        self.grounded = False
        if self.vy<0:
            ceiling=None;spike_edge=None
            for p in platforms:
                if p is self.ignored_platform:continue
                if p.spiked:
                    edge=upward_contact(p,self.x,old_top,self.y-self.body_height)
                    if edge is not None and (spike_edge is None or edge>spike_edge):spike_edge=edge
                if (self.x+15>p.x and self.x-15<p.x+p.w and old_top>=p.y+p.h-.001
                        and self.y-self.body_height<=p.y+p.h):
                    if ceiling is None or p.y+p.h>ceiling.y+ceiling.h:ceiling=p
            if spike_edge is not None and (ceiling is None or spike_edge>=ceiling.y+ceiling.h):
                self.y=spike_edge+self.body_height;self.vy=0.;self.spike_hit=True
            elif ceiling is not None:
                self.y=ceiling.y+ceiling.h+self.body_height
                self.vy=0.;self.buffer=self.coyote=0.;self.floating=False;self.glide_locked=True
                contact(ceiling,'bottom')
        self.fall_origin_y = min(self.fall_origin_y,self.y)
        if self.vy >= 0:
            landing=None
            for p in platforms:
                if p is self.ignored_platform:continue
                if self.x+15>p.x and self.x-15<p.x+p.w and old_bottom<=p.y+1 and self.y>=p.y:
                    if getattr(p,'kind',None)=='rock':
                        left,right=rock_span(p,p.y)
                        if self.x+15<=left or self.x-15>=right:continue
                    # Choose the first crossed surface without sorting or
                    # changing the level's drawing order. Keep stable ties.
                    if landing is None or p.y<landing.y:landing=p
            if landing is not None:
                self.y = landing.y
                self.impact_vy = self.vy
                self.landed_gliding = self.floating
                self.landed_height = 0. if self.floating else max(0.,landing.y-self.fall_origin_y)
                if not was_grounded:
                    self.landing_surface=getattr(landing,'kind','stone')
                    if self.landing_surface=='stone' and getattr(landing,'ground',False):self.landing_surface='floor'
                    self.landing_kind=landing_clip(self.landed_height)
                    if not self.floating and self.impact_vy>100 and self.landing_kind=='land_heavy':
                        self.recovery=LAND_DURATIONS['land_heavy']
                        self.vx=0.;self.buffer=0.;self.coyote=0.
                self.vy = 0
                self.grounded = True
                self.floating = False
                self.glide_locked=False
                self.drop_elapsed=None;self.drop_support=None
        if terrain and not self.grounded:
            for ground in terrain:
                if not ground.x-13<self.x<ground.x+ground.w+13:continue
                surface=ground.height_at(self.x)
                following=(self.vy>=0 and was_grounded and ground.x-13<old_x<ground.x+ground.w+13
                           and abs(old_bottom-ground.height_at(old_x))<1)
                # Sweep feet against the heightfield at BOTH horizontal
                # positions. Comparing old feet to the new uphill height
                # misses contacts when the slope rises faster than descent.
                if not following and not (old_bottom<=ground.height_at(old_x)+1 and self.y>=surface):continue
                body=pg.Rect(round(self.x-15),round(surface-self.body_height),30,self.body_height)
                if following and any(p is not self.ignored_platform and body.colliderect(p.rect) for p in platforms):
                    self.x=old_x;self.vx=0.;surface=ground.height_at(old_x)
                self.impact_vy=self.vy;self.landed_gliding=self.floating
                self.landed_height=0. if self.floating else max(0.,surface-self.fall_origin_y)
                if not was_grounded:
                    self.landing_surface=ground.kind
                    self.landing_kind=landing_clip(self.landed_height)
                    if not self.floating and self.impact_vy>100 and self.landing_kind=='land_heavy':
                        self.recovery=LAND_DURATIONS['land_heavy'];self.vx=0.;self.buffer=self.coyote=0.
                self.y=surface;self.vy=0.;self.grounded=True;self.floating=False
                self.glide_locked=False;self.drop_elapsed=None;self.drop_support=None
                break
