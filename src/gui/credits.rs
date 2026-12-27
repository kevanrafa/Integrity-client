use crate::gui::painter::Painter;
use crate::gui::widgets::{self, Button, HeaderFooter, WIDGET_HEIGHT, WIDGET_WIDTH_BIG};
use crate::gui::{Screen, ScreenCtx, title};
use crate::lang::Key;
use crate::text::LINE_HEIGHT;

const LAYOUT: HeaderFooter = HeaderFooter::new(HeaderFooter::DEFAULT_H, 42.0);

const GITHUB_URL: &str = "https://github.com/kevanrafa/Integrity-client";
const UPSTREAM_URL: &str = "https://github.com/torch-client/torch-client";
const LICENSE_URL: &str = "https://www.gnu.org/licenses/agpl-3.0.html";
const ISSUES_URL: &str = "https://github.com/kevanrafa/Integrity-client/issues";
const WEBSITE_LABEL: &str = "Report an issue";
const LINK_BLUE: u32 = 0x5555FF;

const BUTTONS: [(&str, &str); 3] = [
    ("GitHub", GITHUB_URL),
    ("Upstream", UPSTREAM_URL),
    ("License", LICENSE_URL),
];

const LINES: &[(Key, &str, u32)] = &[
    (Key::NONE, "Integrity Client", 0xFFFFFF),
    (Key::NONE, "Based on Torch Client", 0xA0A0A0),
    (Key::NONE, "", 0),
    (Key::of("credits.licensed_under"), "", 0xE0E0E0),
    (
        Key::NONE,
        "GNU Affero General Public License v3.0",
        0xE0E0E0,
    ),
    (Key::NONE, "(AGPL-3.0).", 0xE0E0E0),
    (Key::NONE, "", 0),
    (Key::of("credits.disclaimer"), "", 0xA0A0A0),
];

const BUTTON_GAP_Y: f32 = 12.0;
const BUTTON_WIDTH: f32 = 64.0;
const BUTTON_GAP_X: f32 = 4.0;
const WEBSITE_GAP_Y: f32 = 8.0;

// The credits illustration is 468x593; it sits left of a 200-wide text column.
const ART_ASPECT: f32 = 468.0 / 593.0;
const ART_GAP: f32 = 14.0;
const ART_EDGE: f32 = 8.0;
const ART_MAX_H: f32 = 196.0;
const COLUMN_W: f32 = 200.0;

fn art_size(vw: f32, vh: f32) -> Option<(f32, f32)> {
    let (_, _, _, content_h) = LAYOUT.content_rect(vw, vh);
    let max_h = (content_h - ART_EDGE).clamp(0.0, ART_MAX_H);
    let max_w = (vw - COLUMN_W - ART_GAP - ART_EDGE).max(0.0);
    let h = max_h.min(max_w / ART_ASPECT).floor();
    (h >= 32.0).then(|| ((h * ART_ASPECT).floor(), h))
}

pub fn draw(p: &mut Painter, ctx: &ScreenCtx, parent: Screen) -> Option<Screen> {
    p.text_centered(
        crate::lang::tr!("credits.title"),
        ctx.vw / 2.0,
        LAYOUT.title_y(),
        0xFFFFFF,
        true,
    );

    let block_h = LINES.len() as f32 * LINE_HEIGHT
        + BUTTON_GAP_Y
        + WIDGET_HEIGHT
        + WEBSITE_GAP_Y
        + LINE_HEIGHT;
    let (_, content_y, _, content_h) = LAYOUT.content_rect(ctx.vw, ctx.vh);

    let art = art_size(ctx.vw, ctx.vh);
    let total_w = art.map_or(COLUMN_W, |(w, _)| w + ART_GAP + COLUMN_W);
    let left = ((ctx.vw - total_w) * 0.5).floor().max(0.0);
    if let Some((art_w, art_h)) = art {
        let art_x = left;
        let art_y = (content_y + (content_h - art_h) * 0.5).floor();
        p.fill(
            art_x - 2.0,
            art_y - 2.0,
            art_w + 4.0,
            art_h + 4.0,
            0x8000_0000,
        );
        p.sprite("branding/credits", art_x, art_y, art_w, art_h);
    }
    let col_x = left + art.map_or(0.0, |(w, _)| w + ART_GAP);

    let mut y = (content_y + (content_h - block_h) * 0.5)
        .floor()
        .max(content_y);
    for &(key, line, color) in LINES {
        let line = key.or(line);
        if !line.is_empty() {
            let w = p.atlas.font.width_str(line);
            p.text_plain(line, (col_x + (COLUMN_W - w) * 0.5).floor(), y, color, true);
        }
        y += LINE_HEIGHT;
    }

    let row = y + BUTTON_GAP_Y;
    let mut button_x = col_x;
    for (label, url) in BUTTONS {
        if Button::new(button_x, row, BUTTON_WIDTH, WIDGET_HEIGHT, label).draw(p, ctx) {
            crate::platform::url::open(url);
        }
        button_x += BUTTON_WIDTH + BUTTON_GAP_X;
    }

    let w = p.atlas.font.width_str(WEBSITE_LABEL);
    let website_x = (col_x + (COLUMN_W - w) * 0.5).floor();
    let website_y = row + WIDGET_HEIGHT + WEBSITE_GAP_Y;
    if title::link(p, ctx, WEBSITE_LABEL, LINK_BLUE, true, website_x, website_y) {
        crate::platform::url::open(ISSUES_URL);
    }

    let done = Button::new(
        widgets::centered_x(ctx.vw),
        LAYOUT.footer_y(ctx.vh),
        WIDGET_WIDTH_BIG,
        WIDGET_HEIGHT,
        crate::lang::tr!("credits.done"),
    )
    .draw(p, ctx);
    (done || ctx.input.escape).then_some(parent)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn credits_art_fits_beside_the_text_column() {
        for (vw, vh) in [(427.0, 240.0), (320.0, 240.0), (640.0, 360.0)] {
            let (w, h) = art_size(vw, vh).expect("art should fit");
            assert!(w > 0.0 && h > 0.0);
            assert!(w + ART_GAP + COLUMN_W <= vw);
            assert!(h <= LAYOUT.content_rect(vw, vh).3);
        }
    }
}
