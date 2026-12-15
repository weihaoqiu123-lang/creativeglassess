"""Render CAD-faithful three-quarter style references without a DCC dependency.

These are design-reference rasterizations of the same BREP solids as the STEP
and GLB files. They are deliberately distinct from product photography.
"""

from pathlib import Path
from math import sqrt

from PIL import Image, ImageDraw, ImageFilter

from catalog import FRONTS, TEMPLES, front_parts, temple_parts

OUT = Path(__file__).resolve().parents[2] / "design/platform"
OUT.mkdir(parents=True, exist_ok=True)
SIZE = (1600, 1000)
CAMERA = (155.0, 74.0, 260.0)
TARGET = (0.0, -4.0, -48.0)
LIGHT = (-.45, .7, .8)


def normalize(v):
    length = sqrt(sum(x*x for x in v))
    if length < 1e-9:
        return tuple(0 for _ in v)
    return tuple(x / length for x in v)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


forward = normalize(tuple(t-c for t,c in zip(TARGET,CAMERA)))
right = normalize(cross(forward, (0,1,0)))
up = cross(right, forward)
light = normalize(LIGHT)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def coords(v):
    return (v.X, v.Y, v.Z)


def point(v, scale=5.3):
    pos = coords(v)
    rel = tuple(p-t for p,t in zip(pos,TARGET))
    return (800 + dot(rel,right)*scale, 470 - dot(rel,up)*scale, dot(rel,forward))


def draw_style(front_id):
    temple_id = front_id if front_id in TEMPLES else ("metal" if front_id == "square" else "acetate")
    image = Image.new("RGB", SIZE, "#e9e6df")
    background = ImageDraw.Draw(image)
    for y in range(SIZE[1]):
        t = y/SIZE[1]
        background.line((0,y,SIZE[0],y), fill=(int(236-14*t),int(232-17*t),int(224-17*t)))
    shadow = Image.new("RGBA", SIZE)
    ImageDraw.Draw(shadow).ellipse((345,675,1330,850), fill=(36,34,31,55))
    shadow = shadow.filter(ImageFilter.GaussianBlur(55))
    image = Image.alpha_composite(image.convert("RGBA"), shadow)

    tris = []
    for item in front_parts(front_id) + temple_parts(temple_id):
        vertices, faces = item.tessellate(.32,.20)
        color = tuple(item.color)
        rgb = tuple(round(min(1,max(0,c))*255) for c in color[:3])
        for i,j,k in faces:
            verts = (vertices[i],vertices[j],vertices[k])
            points = [point(v) for v in verts]
            a,b,c = (coords(v) for v in verts)
            normal = normalize(cross(tuple(b[m]-a[m] for m in range(3)),
                                     tuple(c[m]-a[m] for m in range(3))))
            intensity = .56 + .40*max(0,dot(normal,light))
            if "lens_blank" in item.label:
                base = (126,139,141) if front_id in ("btc","shib") else (189,198,193)
                if front_id == "bonk": base = (105,78,98)
                fill = tuple(int(v*.76+225*.24) for v in base)
            else:
                fill = tuple(min(255,int(channel*intensity+17)) for channel in rgb)
            tris.append((sum(p[2] for p in points)/3,
                         [(p[0],p[1]) for p in points], fill))
    tris.sort(reverse=True, key=lambda row: row[0])
    paint = ImageDraw.Draw(image)
    for _, polygon, fill in tris:
        paint.polygon(polygon, fill=(*fill,255))

    # Consistent art direction: object first, reference information in margin.
    ink = (33,36,36,255)
    accent = tuple(round(c*255) for c in tuple(FRONTS[front_id].accent)[:3]) + (255,)
    paint.line((72,77,1528,77), fill=(82,83,79,95), width=2)
    paint.rectangle((72,76,135,81), fill=accent)
    paint.text((72,104), f"CG / M SYSTEM     {FRONTS[front_id].name}", fill=ink)
    paint.text((72,894), f"{FRONTS[front_id].line}  /  FRONT + {TEMPLES[temple_id].name}", fill=ink)
    paint.text((72,924), "CAD-derived view  /  145 mm front  /  144 mm temple depth", fill=(91,95,93,255))
    path = OUT / f"{front_id}-cad-three-quarter.png"
    image.convert("RGB").save(path, quality=95)
    print(path)


if __name__ == "__main__":
    for front_id in FRONTS:
        draw_style(front_id)
