# Visual assets: photos, renders, scenes

Product renders, realistic 3D objects, material close-ups, photographic scenes and layered parallax backgrounds are **images**. An improvised CSS, SVG, canvas or 3D stand-in is a downgrade that the comparison will expose. Code-native graphics are a different thing, and fully legitimate when they *are* the idea: shaders, procedural light, ASCII, icons, abstract geometry, charts.

## Who makes the images

Decide this only when the design needs real imagery, and before you commit to a direction:

| Situation | Do |
|---|---|
| The user supplied images | Use them and check each against the layout. |
| You have an image-generation tool, and using it is allowed | Generate from a spec (below), then check the result. |
| Nobody knows whether the user can generate images | Ask once. In an unattended run, treat the answer as "no" and say so. |
| The user can generate | Compose the page first, then hand over the specs. Build sized slots: final path, `aspect-ratio`, and a tone close to the image's average. |
| Nobody can | Change the direction, not the quality bar: licensed photography (check the licence), or a concept carried by type, layout, colour, real data, procedural graphics or interaction. |

A page that depends on missing images is either finished with them or redesigned without them. Never ship an empty slot as if it were the design.

## Spec, one block per image (`ASSETS.md` when there are several)

```markdown
### hero-product — `img/hero/product.webp`
Purpose: main hero object, right column, ~46% of width at 1440
Size: 2400×2400 · 1:1 · WebP with alpha, no baked ground shadow
Camera: three-quarter from above, 35°, 85 mm · Light: key top-left 4500 K, soft rim right (= page light)
Parallax: layer 2 of 3, +12% bleed · Mobile: separate 4:5 crop, object at 50% / 45%
Prompt (EN): subject, material, details, angle, light, style, background; must NOT contain text, logos, extra objects
```

Decide composition and motion before writing prompts: the image is made for the layout. A parallax set shares one camera, horizon, light and grade, with 10–15% extra margin per layer.

## When the images arrive

Open every file and check the angle, light direction, alpha edges, grade and framing. Then fit the page to the image, not the other way round:
- **Anchor overlays to image coordinates.** Hotspots and glows on a lit window are stored as fractions of the image and converted with the same `object-fit` maths the browser uses, recomputed on resize:

```js
// cover-fit: where does point (fx, fy) of an iw×ih image land in a bw×bh box?
const coverPt = (bw, bh, iw, ih, fx, fy, ox = .5, oy = .5) => {
  const k = Math.max(bw / iw, bh / ih), rw = iw * k, rh = ih * k;
  return { x: (bw - rw) * ox + fx * rw, y: (bh - rh) * oy + fy * rh };
};
```
- Where `cover` blows the object up on extreme ratios, switch to width-fit plus a masked fade.
- Hide placeholder layers once the image has loaded.
- Finish the surroundings: a contact shadow, light spilling onto nearby surfaces, the transition into the page background, and one colour grade for every image on the page.
