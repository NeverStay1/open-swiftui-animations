import tkinter as tk
import math
import random
import time

# ── Palette ────────────────────────────────────────────────────────────────
BG          = "#0d0d1a"
CARD_BG     = "#12122a"
ACCENT      = "#7c3aed"
ACCENT_GLOW = "#a855f7"
BTN_HOVER   = "#6d28d9"
TEXT_MAIN   = "#f5f3ff"
TEXT_SUB    = "#a78bfa"
RING_COLS   = ["#7c3aed", "#a855f7", "#c084fc", "#e879f9", "#f0abfc"]

FONT_HUGE   = ("Helvetica", 96, "bold")
FONT_LABEL  = ("Helvetica", 13)
FONT_BTN    = ("Helvetica", 18, "bold")
FONT_RESET  = ("Helvetica", 11)


# ── Particle ────────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        angle  = random.uniform(0, 2 * math.pi)
        speed  = random.uniform(3, 9)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life   = 1.0
        self.decay  = random.uniform(0.02, 0.06)
        self.radius = random.uniform(4, 10)
        col = random.choice(RING_COLS)
        self.id = canvas.create_oval(
            x - self.radius, y - self.radius,
            x + self.radius, y + self.radius,
            fill=col, outline=""
        )

    def update(self):
        self.life -= self.decay
        if self.life <= 0:
            self.canvas.delete(self.id)
            return False
        self.vy += 0.3                     # gravity
        self.canvas.move(self.id, self.vx, self.vy)
        # fade: shrink radius
        r = self.radius * self.life
        coords = self.canvas.coords(self.id)
        if coords:
            cx = (coords[0] + coords[2]) / 2
            cy = (coords[1] + coords[3]) / 2
            self.canvas.coords(self.id, cx - r, cy - r, cx + r, cy + r)
        return True


# ── Ripple ──────────────────────────────────────────────────────────────────
class Ripple:
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x, self.y = x, y
        self.radius = 0
        self.max_r  = 120
        self.life   = 1.0
        self.id = canvas.create_oval(
            x, y, x, y,
            outline=ACCENT_GLOW, width=2, fill=""
        )

    def update(self):
        self.radius += 6
        self.life    = 1 - self.radius / self.max_r
        if self.life <= 0:
            self.canvas.delete(self.id)
            return False
        r = self.radius
        self.canvas.coords(
            self.id,
            self.x - r, self.y - r,
            self.x + r, self.y + r
        )
        # convert alpha to hex shade
        shade = int(self.life * 255)
        col   = "#{:02x}{:02x}{:02x}".format(shade // 4, shade // 10, shade)
        self.canvas.itemconfig(self.id, outline=col)
        return True


# ── App ─────────────────────────────────────────────────────────────────────
class ButtonCounter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Button Counter")
        self.resizable(False, False)
        self.configure(bg=BG)

        W, H = 520, 640
        self.geometry(f"{W}x{H}")
        self._center()

        self.count      = 0
        self.particles  = []
        self.ripples    = []
        self._scale     = 1.0
        self._scale_dir = 0          # 0 = idle, 1 = grow, -1 = shrink
        self._pulse_t   = 0          # ring pulse angle
        self._milestone = False      # milestone flash state
        self._hover     = False

        # ── canvas (full window) ──
        self.canvas = tk.Canvas(self, width=W, height=H,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()

        # ── background ring (decorative) ──
        self._ring_items = [
            self.canvas.create_arc(
                W//2 - 185, 180,
                W//2 + 185, 550,
                start=i * 60, extent=55,
                outline=RING_COLS[i % len(RING_COLS)],
                width=3, style="arc"
            )
            for i in range(6)
        ]

        # ── card ──
        self._rounded_rect(W//2 - 180, 40, W//2 + 180, 320,
                           radius=30, fill=CARD_BG, outline="#1e1e40", width=1)

        # ── title ──
        self.canvas.create_text(W//2, 75, text="PRESS COUNTER",
                                font=("Helvetica", 14, "bold"),
                                fill=TEXT_SUB, anchor="center")

        # ── counter label ──
        self.count_id = self.canvas.create_text(
            W//2, 190, text="0",
            font=FONT_HUGE, fill=TEXT_MAIN, anchor="center"
        )

        # ── sub-label ──
        self.sub_id = self.canvas.create_text(
            W//2, 295, text="presses",
            font=FONT_LABEL, fill=TEXT_SUB, anchor="center"
        )

        # ── glow circle behind button ──
        self.glow_id = self.canvas.create_oval(
            W//2 - 85, 370, W//2 + 85, 540,
            fill="#1a0a3a", outline=""
        )

        # ── button ──
        self.btn_id = self.canvas.create_oval(
            W//2 - 70, 385, W//2 + 70, 525,
            fill=ACCENT, outline=ACCENT_GLOW, width=2
        )
        self.btn_text_id = self.canvas.create_text(
            W//2, 455, text="PRESS",
            font=FONT_BTN, fill=TEXT_MAIN, anchor="center"
        )

        # ── reset button ──
        self.reset_id = self.canvas.create_text(
            W//2, 585, text="↺  reset",
            font=FONT_RESET, fill=TEXT_SUB, anchor="center"
        )

        # ── milestone flash overlay ──
        self.flash_id = self.canvas.create_rectangle(
            0, 0, W, H, fill=ACCENT, outline="", state="hidden"
        )

        # ── bind events ──
        for item in (self.btn_id, self.btn_text_id):
            self.canvas.tag_bind(item, "<Button-1>",   self._on_press)
            self.canvas.tag_bind(item, "<Enter>",      self._on_hover_in)
            self.canvas.tag_bind(item, "<Leave>",      self._on_hover_out)

        self.canvas.tag_bind(self.reset_id, "<Button-1>", self._on_reset)
        self.canvas.tag_bind(self.reset_id, "<Enter>",
            lambda e: self.canvas.itemconfig(self.reset_id, fill=TEXT_MAIN))
        self.canvas.tag_bind(self.reset_id, "<Leave>",
            lambda e: self.canvas.itemconfig(self.reset_id, fill=TEXT_SUB))

        self._animate()

    # ── helpers ─────────────────────────────────────────────────────────────
    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 520) // 2
        y  = (sh - 640) // 2
        self.geometry(f"520x640+{x}+{y}")

    def _rounded_rect(self, x1, y1, x2, y2, radius=20, **kwargs):
        pts = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1,
        ]
        return self.canvas.create_polygon(pts, smooth=True, **kwargs)

    # ── button center ────────────────────────────────────────────────────────
    def _btn_center(self):
        W = 520
        return W // 2, 455

    # ── events ───────────────────────────────────────────────────────────────
    def _on_press(self, event=None):
        self.count += 1
        self.canvas.itemconfig(self.count_id, text=str(self.count))

        # bounce scale
        self._scale_dir = 1
        self._scale     = 1.0

        # particles + ripple at button center
        bx, by = self._btn_center()
        for _ in range(28):
            self.particles.append(Particle(self.canvas, bx, by))
        self.ripples.append(Ripple(self.canvas, bx, by))

        # colour shift on button
        self.canvas.itemconfig(self.btn_id, fill=BTN_HOVER)
        self.after(120, lambda: self.canvas.itemconfig(self.btn_id, fill=ACCENT))

        # milestone flash every 10
        if self.count % 10 == 0:
            self._do_milestone_flash()

    def _on_hover_in(self, event=None):
        self._hover = True
        self.canvas.itemconfig(self.btn_id, fill=BTN_HOVER)
        self.canvas.itemconfig(self.glow_id, fill="#2d0a5a")

    def _on_hover_out(self, event=None):
        self._hover = False
        self.canvas.itemconfig(self.btn_id, fill=ACCENT)
        self.canvas.itemconfig(self.glow_id, fill="#1a0a3a")

    def _on_reset(self, event=None):
        self.count = 0
        self.canvas.itemconfig(self.count_id, text="0")
        for p in self.particles:
            self.canvas.delete(p.id)
        self.particles.clear()

    # ── milestone flash ───────────────────────────────────────────────────────
    def _do_milestone_flash(self, step=0, max_steps=8):
        if step >= max_steps:
            self.canvas.itemconfig(self.flash_id, state="hidden")
            return
        alpha = int((1 - step / max_steps) * 60)
        col   = "#{:02x}{:02x}{:02x}".format(alpha // 2, 0, alpha)
        self.canvas.itemconfig(self.flash_id, fill=col, state="normal")
        self.after(40, lambda: self._do_milestone_flash(step + 1, max_steps))

    # ── animation loop ────────────────────────────────────────────────────────
    def _animate(self):
        W = 520
        # rotate decorative rings
        self._pulse_t += 0.012
        for i, ring in enumerate(self._ring_items):
            start = (i * 60 + self._pulse_t * 40) % 360
            self.canvas.itemconfig(ring, start=start, extent=55)

        # bounce counter
        if self._scale_dir == 1:
            self._scale = min(self._scale + 0.06, 1.25)
            if self._scale >= 1.25:
                self._scale_dir = -1
        elif self._scale_dir == -1:
            self._scale = max(self._scale - 0.05, 1.0)
            if self._scale <= 1.0:
                self._scale_dir = 0

        if self._scale_dir != 0:
            self.canvas.itemconfig(
                self.count_id,
                font=("Helvetica", int(96 * self._scale), "bold")
            )
        else:
            self.canvas.itemconfig(self.count_id, font=FONT_HUGE)

        # idle button pulse
        if self._scale_dir == 0:
            pulse = 0.5 + 0.5 * math.sin(self._pulse_t * 3)
            glow_r = int(50 + pulse * 20)
            cx, cy = self._btn_center()
            self.canvas.coords(
                self.glow_id,
                cx - glow_r - 30, cy - glow_r - 55,
                cx + glow_r + 30, cy + glow_r + 55
            )

        # particles
        self.particles = [p for p in self.particles if p.update()]

        # ripples
        self.ripples = [r for r in self.ripples if r.update()]

        self.after(16, self._animate)   # ~60 fps


# ── entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = ButtonCounter()
    app.mainloop()
