"""Offline rigid-part animation. One body and fixed-size bones for every pose.

No generated full-body inbetweens are used: their changing proportions cannot
be corrected by aligning the soles. All rasterization happens during baking.
"""
import math
from PIL import Image, ImageDraw, ImageFilter

SIZE = 512


def angle(a, b):
    return math.atan2(b[1]-a[1], b[0]-a[0])


def rigid_point(point, pivot, target, rotation):
    c, s = math.cos(rotation), math.sin(rotation)
    x, y = point[0]-pivot[0], point[1]-pivot[1]
    return target[0]+c*x-s*y, target[1]+s*x+c*y


def part(source, polygon):
    mask = Image.new('L', source.size)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    result = Image.new('RGBA', source.size)
    result.paste(source, (0, 0), mask.filter(ImageFilter.GaussianBlur(.6)))
    return result


def place(layer, pivot, target, rotation):
    """Inverse affine sampling, constant scale; subpixel movement is baked."""
    c, s = math.cos(rotation), math.sin(rotation)
    tx = pivot[0]-c*target[0]-s*target[1]
    ty = pivot[1]+s*target[0]-c*target[1]
    return layer.transform((SIZE, SIZE), Image.Transform.AFFINE,
                           (c, s, tx, -s, c, ty), Image.Resampling.BICUBIC)


def elbow(shoulder, wrist, upper, lower, side):
    dx, dy = wrist[0]-shoulder[0], wrist[1]-shoulder[1]
    distance = math.hypot(dx, dy)
    if not abs(upper-lower)-1e-6 <= distance <= upper+lower+1e-6:
        raise ValueError('Unreachable wrist target would separate the arm joints')
    along = (upper*upper-lower*lower+distance*distance)/(2*distance)
    height = math.sqrt(max(0., upper*upper-along*along))
    return (shoulder[0]+along*dx/distance-side*height*dy/distance,
            shoulder[1]+along*dy/distance+side*height*dx/distance)


class AresRig:
    def __init__(self, assets):
        source = Image.open(assets/'ares-rig-reference-v1.png').convert('RGBA').resize((SIZE, SIZE), Image.Resampling.LANCZOS)
        self.body = Image.open(assets/'ares-rig-body-source-v1.png').convert('RGBA').resize((SIZE, SIZE), Image.Resampling.LANCZOS)
        # Source locations are in the single approved resting pose. Each part
        # is sampled from it once and remains rigid throughout all sequences.
        self.right = ((311, 143), (343, 199), (366, 244))
        self.left = ((192, 145), (168, 201), (138, 265))
        self.right_upper = part(source, [(297,132),(311,128),(325,139),(340,166),(351,198),(341,210),(325,200),(314,175)])
        self.right_lower = part(source, [(333,194),(349,191),(362,213),(376,241),(366,253),(354,246),(342,220),(331,206)])
        sheet = Image.open(assets/'ares-actions-source-v2.png').convert('RGBA')
        w,h=sheet.size
        attack=sheet.crop((w//3,0,w*2//3,h//2)).resize((SIZE,SIZE),Image.Resampling.LANCZOS)
        self.weapon = part(attack, [(360,140),(372,154),(387,145),(401,124),(398,116),(411,113),(460,12),(444,16),(377,93),(369,94),(366,104),(375,113),(363,128)])
        self.left_upper = part(source, [(184,134),(203,142),(199,164),(181,194),(176,210),(157,205),(159,184),(173,153)])
        self.left_lower = part(source, [(158,193),(178,202),(166,227),(148,259),(134,265),(125,258),(131,244),(145,216)])
        high=sheet.crop((0,h//2,w//3,h)).resize((SIZE,SIZE),Image.Resampling.LANCZOS)
        shield_mask = Image.new('L', (SIZE, SIZE))
        ImageDraw.Draw(shield_mask).ellipse((99,92,254,263),fill=255)
        self.shield = Image.new('RGBA', (SIZE, SIZE))
        self.shield.paste(high,(0,0),shield_mask)
        # The base is static; these locations never depend on the pose bounds.
        self.right_shoulder = self.right[0]
        self.left_shoulder = self.left[0]
        self.weapon_pivot=(365,145)
        self.hilt, self.tip = (384,109), (454,18)
        self.weapon_angle = angle(self.hilt, self.tip)

    @staticmethod
    def ease(t):
        return t*t*(3-2*t)

    def draw(self, guard=0., gesture=0., invoke=False):
        # Interpolate joint targets, never painted body bounds or character size.
        t=self.ease(gesture);g=self.ease(guard)
        wrist=(366+(376-366)*t-25*math.sin(math.pi*t), 244+((166 if invoke else 150)-244)*t)
        idle_angle=math.atan2(62,-112)
        target_angle=idle_angle+((-math.pi/2 if invoke else math.radians(-52))-idle_angle)*t
        result=self.body.copy()
        for right, target in ((False,(138+5*g,265-160*g)),(True,wrist)):
            joints=self.right if right else self.left
            shoulder=self.right_shoulder if right else self.left_shoulder
            lengths=[math.dist(joints[i],joints[i+1]) for i in (0,1)]
            joint=elbow(shoulder,target,*lengths,1 if right else -1)
            upper=self.right_upper if right else self.left_upper
            lower=self.right_lower if right else self.left_lower
            result.alpha_composite(place(upper,joints[0],shoulder,angle(shoulder,joint)-angle(*joints[:2])))
            result.alpha_composite(place(lower,joints[1],joint,angle(joint,target)-angle(*joints[1:])))
        rotation=target_angle-self.weapon_angle
        result.alpha_composite(place(self.weapon,self.weapon_pivot,wrist,rotation))
        metal=place(self.shield,(177,178),(172+5*g,338-160*g),0.)
        result.alpha_composite(metal)
        return result,metal,rigid_point(self.hilt,self.weapon_pivot,wrist,rotation),rigid_point(self.tip,self.weapon_pivot,wrist,rotation)
