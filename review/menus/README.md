# Vice Coast menus

The pause menu keeps all eight sections visible in portrait. Jobs tracks completed missions in the current town. The garage and weapon shop show cash and keep the selected row in place after a purchase.

| Jobs · 390 × 844 | Settings · 390 × 844 |
|---|---|
| ![Jobs on a phone](phone-jobs.jpg) | ![Settings on a phone](phone-settings.jpg) |

![Title and character picker](title.jpg)
![Jobs on desktop](jobs.jpg)

Run `node tools/menu-review.mjs` with Chromium to reproduce these views. This uses a temporary browser profile, changes volume, then buys the last available car with test funds and verifies that focus stays on that car. Run `npm run screens` for layout coverage and `npm run inputs` for controls. These are software-rendered browser captures.
