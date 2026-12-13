# Visual assets: renders, photos, scenes

Product renders, realistic 3D objects, material-rich close-ups, photographic scenes and layered parallax backgrounds are images. An improvised CSS/SVG/canvas/3D model of them is a downgrade that the comparison will expose. Code-native graphics are a different thing and fully legitimate when they are the design idea: shaders, procedural noise and light, ASCII, icons, abstract geometry, charts and interactive visualisations.

## 1. The asset gate

Run it before choosing a direction, and only when the design needs real imagery. If it doesn't, or the user already said what they can do, skip the questions.

| Situation | Do |
|---|---|
| The user supplied images | use them; check each against the layout (§4) |
| You have an image-generation tool | generate the assets yourself, from a spec written as in §3, then check them (§4) |
| No tool; the user's access is unknown | ask once: "Can you generate images (e.g. with an image model)? If not, I'll design around photography/typography instead." In an unattended run, treat it as "no" and say so in the report |
| The user can generate | compose first (§2), then write the specs (§3); build with sized slots (final path, `aspect-ratio`, a tone close to the image's average colour) so the page is finished the moment the files land |
| Nobody can generate | change the direction, not the quality: licensed photography (check the licence, credit if required, note it in the report), or a concept carried by typography, layout, colour, real data, procedural graphics or interaction. Re-run the identity test from [art-direction](art-direction.md) on the new direction |

Never ship a slot as if it were the design: a page that depends on missing images is either finished with them, or redesigned without them.

## 2. Decide composition and motion first

Before writing any prompt, decide for each image: where it sits, how big (as % of the viewport), what overlaps it, which way the page light falls, whether it moves (parallax layer, hover tilt, scroll) and what must stay visible on mobile. The image is made for the layout, not the other way round.

## 3. The spec — one block per image (`ASSETS.md` when there are several)

```markdown
### hero-product — `img/hero/product.webp`
Purpose: main hero object, right column, ~46% of width at 1440
Size: 2400×2400 px · 1:1 · WebP with alpha
Background: transparent (real alpha, no ground shadow baked in)
Camera: three-quarter from above, 35°, 85 mm equivalent
Light: key top-left, warm 4500 K; soft rim from the right — same as the page light
Parallax: layer 2 of 3 (speed 0.6); +12% bleed on every side
Mobile: separate crop `img/hero/product-m.webp`, 4:5, object centred at 50% / 45%
Prompt (EN): <subject, material, details, angle, light, style, background, and what must NOT appear: text, logos, extra objects>
```

**Parallax sets**: background, mid-ground, object, foreground/particles as separate images with alpha, one camera and horizon, one light, one colour grade, each with 10–15% extra margin for movement. Put the layer diagram and speeds at the top of `ASSETS.md`.

## 4. When the images arrive

Open every file and check it against the spec: angle, light direction, alpha edges, grade, where the object actually sits in the frame. Reject and re-prompt anything that contradicts the page light or crops the object.

Then adapt the page to the real image — not the reverse:
- **Anchor overlays to image coordinates.** Hotspots, glows on a lit window, sparks from a chimney: store their positions as fractions of the image (e.g. window at 55.6% / 38.7%) and convert to page pixels with the same `object-fit` math the browser uses, recomputed on resize:

```js
// cover-fit: where does point (fx, fy) of an iw×ih image land in a bw×bh box?
const coverPt = (bw, bh, iw, ih, fx, fy, ox = .5, oy = .5) => {
  const k = Math.max(bw / iw, bh / ih), rw = iw * k, rh = ih * k;
  return { x: (bw - rw) * ox + fx * rw, y: (bh - rh) * oy + fy * rh };
};
```
- On frames taller or wider than the image's ratio, `cover` can blow the object up; switch to width-fit plus a masked fade, and keep the anchors working from the real image box.
- Hide fallback/placeholder layers once the image has loaded so they don't bleed through.
- Finish the surroundings: contact shadow under the object, the object's light spilling onto nearby surfaces, the transition from the image into the page background, one colour grade for all images on the page.
