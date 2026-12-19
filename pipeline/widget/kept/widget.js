// Fungo's journal: polaroid cards from Super Fungo 3D, one level a day. Tap the card to flip it to his note and back.
// Medium shows the photo and the note side by side. A new card from today's level comes up every 30 minutes.
const REPO = "https://raw.githubusercontent.com/euchalik/fungo-snaps/main/";
const DAYS = [{ cards: [{ f: "cards/snow_f.jpg", b: "cards/snow_b.jpg" }, { f: "cards/man_f.jpg", b: "cards/man_b.jpg" }, { f: "cards/lights_f.jpg", b: "cards/lights_b.jpg" }] }];
const STEP = 30 * 60000, DAY = 86400000;
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const GROUND = "#261830";

const pick = ctx => {
  const days = ctx.state.days && ctx.state.days.length ? ctx.state.days : DAYS;
  const local = ctx.now - new Date(ctx.now).getTimezoneOffset() * 60000;
  const d = days[Math.floor(local / DAY) % days.length], cards = d.cards && d.cards.length ? d.cards : DAYS[0].cards;
  const i = (Math.floor(ctx.now / STEP) + ctx.state.skip) % cards.length;
  return { c: cards[i], i };
};

widget = {
  layout: 2,
  initialState: { days: DAYS, flip: false, skip: 0 },
  refreshMinutes: 180,
  async load(ctx) {
    const r = await fetch(REPO + "cards.json");
    if (!r.ok) throw new Error("HTTP " + r.status + " for the card list: " + (await r.text()).slice(0, 200));
    const j = await r.json();
    if (!j || !Array.isArray(j.days) || !j.days.length) throw new Error("bad card list");
    ctx.state.days = j.days.filter(d => d && Array.isArray(d.cards) && d.cards.length).slice(0, 60);
  },
  actions: { flip(ctx) { ctx.state.flip = !ctx.state.flip; } },
  timeline(ctx) {
    const next = Math.floor(ctx.now / STEP) * STEP + STEP + 1000;
    return Array.from({ length: 12 }, (_, k) => ({ at: next + k * STEP, state: { flip: false } }));
  },
  render(ctx) {
    const { c, i } = pick(ctx), W = ctx.width, H = ctx.height;
    const root = { ...FULL, fullBleed: true, padding: 0, containerBackground: { linear: [GROUND, GROUND] }, color: "#FFFFFF", tint: "#FFFFFF" };
    if (ctx.family === "medium" || ctx.family === "extraWide")
      return HStack({ ...root, spacing: 0 },
        Image(REPO + c.f, { mode: "fill", width: W / 2, height: H, media: true, label: "Fungo's photo" }),
        Image(REPO + c.b, { mode: "fill", width: W / 2, height: H, media: true, label: "Fungo's note" }));
    const side = ctx.state.flip ? c.b : c.f;
    return ZStack(root,
      Button({ action: "flip", style: "plain" },
        ZStack({ width: W - 16, height: H - 16 },
          Image(REPO + side, { mode: "fit", width: W - 16, height: H - 16, media: true, label: ctx.state.flip ? "Fungo's note, tap for the photo" : "Fungo's photo, tap for his note",
            id: side, transition: "push:trailing", animation: { curve: "snappy", value: String(ctx.state.flip) + i } }))));
  },
  extraWide: ctx => widget.render(ctx),
  leftOut: { medium: ["flip"] },   // medium shows both sides at once
};
