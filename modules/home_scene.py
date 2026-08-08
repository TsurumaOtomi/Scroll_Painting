"""首页：四季山水长卷。"""



from __future__ import annotations



from typing import Optional



import pygame



from modules.animation import CloudLayer, InkTransition, WaveAnimation

from modules.painter import (

    Hotspot,

    draw_glow_hint,

    draw_lantern,

    draw_lotus,

    draw_mountains,

    draw_moon,

    draw_seal,

    draw_season_label,

    draw_sun,

    draw_tree,

    draw_water,

)

from modules.scene import Scene

from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH

from modules.text import find_chinese_font





# 四季区域配置：每季两棵主树 + 特殊节点，树木即节气入口

SEASON_LAYOUT = [

    {

        "season": "spring",

        "label": "春意萌发",

        "decor": ("sun", 420, 0.22),

        "entries": [

            {"id": "lichun", "label": "立春", "x": 260, "scale": 0.82, "style": "tree"},

            {"id": "chunfen", "label": "春分", "x": 620, "scale": 0.88, "style": "tree"},

            {"id": "qingming", "label": "清明", "x": 960, "scale": 0.0, "style": "lantern"},

        ],

    },

    {

        "season": "summer",

        "label": "夏日生长",

        "decor": ("lotus", 1680, 0.85),

        "entries": [

            {"id": "lixia", "label": "立夏", "x": 1380, "scale": 0.90, "style": "tree"},

            {"id": "xiaoshu", "label": "小暑", "x": 1780, "scale": 0.95, "style": "tree"},

        ],

    },

    {

        "season": "autumn",

        "label": "秋色静美",

        "decor": ("sun", 2880, 0.20),

        "entries": [

            {"id": "liqiu", "label": "立秋", "x": 2580, "scale": 0.88, "style": "tree"},

            {"id": "qiufen", "label": "秋分", "x": 2980, "scale": 0.92, "style": "tree"},

        ],

    },

    {

        "season": "winter",

        "label": "冬藏养心",

        "decor": ("moon", 4100, 0.16),

        "entries": [

            {"id": "_plum1", "label": "", "x": 3780, "scale": 0.85, "style": "tree", "clickable": False},

            {"id": "dongzhi", "label": "冬至", "x": 4080, "scale": 0.0, "style": "lantern"},

            {"id": "_plum2", "label": "", "x": 4380, "scale": 0.88, "style": "tree", "clickable": False},

        ],

    },

]



TOTAL_TERMS = 8





class HomeScene(Scene):

    """横向四季长卷，节气热点绑定在对应季节的树木与节日灯笼上。"""



    SCROLL_WIDTH = DESIGN_WIDTH * 2.5



    def __init__(self, manager) -> None:

        super().__init__(manager)

        self.scroll_x = 0.0

        self.auto_speed = 15.0

        self.dragging = False

        self.drag_start = 0

        self.scroll_start = 0.0

        self.clouds = CloudLayer(6)

        self.waves = WaveAnimation()

        self.transition = InkTransition()

        self.pending_term: Optional[str] = None

        self.hover_id: Optional[str] = None

        self.pulse = 0.0

        self.seal_font = find_chinese_font(20)

        self.hint_font = find_chinese_font(24)

        self.season_font = find_chinese_font(72)

        self.visited: set[str] = set()

        self.hotspots: list[Hotspot] = []

        self._visual_trees: list[dict] = []

        self._build_hotspots()

        self._prerendered_background: Optional[pygame.Surface] = None

        self._prerender_background()



    def _segment_bounds(self) -> list[tuple[float, float, str, str]]:

        quarter = self.SCROLL_WIDTH * 0.25

        return [

            (0, quarter, "spring", "春意萌发"),

            (quarter, quarter * 2, "summer", "夏日生长"),

            (quarter * 2, quarter * 3, "autumn", "秋色静美"),

            (quarter * 3, self.SCROLL_WIDTH, "winter", "冬藏养心"),

        ]



    def _build_hotspots(self) -> None:

        y_ground = int(DESIGN_HEIGHT * 0.72)

        self.hotspots = []

        self._visual_trees = []



        for block in SEASON_LAYOUT:

            season = block["season"]

            for entry in block["entries"]:

                tx = entry["x"]

                scale = entry["scale"]

                style = entry["style"]

                clickable = entry.get("clickable", True)

                tree_id = entry["id"]



                if scale > 0:

                    self._visual_trees.append(

                        {"x": tx, "season": season, "scale": scale, "sway_offset": tx * 0.01}

                    )



                if not clickable or tree_id.startswith("_"):

                    continue



                if style == "lantern":

                    rect = pygame.Rect(tx - 36, y_ground - 175, 72, 88)

                else:

                    crown_y = y_ground - int(90 * scale)

                    rect = pygame.Rect(tx - 50, crown_y - 55, 100, 110)



                self.hotspots.append(

                    Hotspot(

                        id=tree_id,

                        rect=rect,

                        label=entry["label"],

                        hint_shape="lantern" if style == "lantern" else "tree",

                        style=style,

                        clickable=True,

                        season=season,

                        tree_x=tx,

                        tree_scale=scale,

                    )

                )



    def _prerender_background(self) -> None:

        paint_h = int(DESIGN_HEIGHT * 0.85)

        self._prerendered_background = pygame.Surface((int(self.SCROLL_WIDTH), paint_h))



        for x0, x1, season, label in self._segment_bounds():

            seg_w = int(x1 - x0)

            seg = pygame.Surface((seg_w, paint_h))

            draw_mountains(seg, season)

            draw_water(seg, int(paint_h * 0.82))

            draw_season_label(seg, seg_w // 2, int(paint_h * 0.38), label, self.season_font)

            self._prerendered_background.blit(seg, (int(x0), 0))



    def on_enter(self, **kwargs) -> None:

        self.scroll_x = 0.0

        self.pending_term = None

        self.transition.active = False

        visited = kwargs.get("visited")

        if visited:

            self.visited = set(visited)



    def update(self, dt: float) -> None:

        self.pulse += dt * 3

        if not self.dragging and not self.transition.active:

            self.scroll_x += self.auto_speed * dt

            max_scroll = self.SCROLL_WIDTH - DESIGN_WIDTH

            if self.scroll_x > max_scroll:

                self.scroll_x = 0.0

        self.clouds.update(dt, int(self.SCROLL_WIDTH))

        self.waves.update(dt)

        self.transition.update(dt)



    def _draw_season_decor(self, surface: pygame.Surface, paint_h: int) -> None:

        scroll = int(self.scroll_x)

        y_water = int(paint_h * 0.85)

        for block in SEASON_LAYOUT:

            decor = block.get("decor")

            if not decor:

                continue

            kind, wx, y_ratio = decor

            sx = int(wx - scroll)

            if sx < -120 or sx > DESIGN_WIDTH + 120:

                continue

            if kind == "sun":

                draw_sun(surface, sx, int(paint_h * y_ratio), 38)

            elif kind == "moon":

                draw_moon(surface, sx, int(paint_h * y_ratio), 34)

            elif kind == "lotus":

                draw_lotus(surface, sx, y_water)



    def draw(self, surface: pygame.Surface) -> None:

        paint_h = int(DESIGN_HEIGHT * 0.85)

        scroll = int(self.scroll_x)

        y_tree = int(paint_h * 0.80)



        if self._prerendered_background:

            view_rect = pygame.Rect(scroll, 0, DESIGN_WIDTH, paint_h)

            surface.blit(self._prerendered_background, (0, 0), view_rect)



        for tree in self._visual_trees:

            sx = int(tree["x"] - scroll)

            draw_tree(

                surface,

                sx,

                y_tree,

                tree["scale"],

                tree["season"],

                self.pulse + tree["sway_offset"],

            )



        self._draw_season_decor(surface, paint_h)



        for hs in self.hotspots:

            draw_rect = hs.rect.move(-scroll, 0)

            wx, wy = draw_rect.centerx, draw_rect.centery

            visited = hs.id in self.visited

            if hs.style == "lantern":
                if hs.id == self.hover_id and not visited:
                    draw_glow_hint(surface, wx, wy, 40, self.pulse)
                draw_lantern(
                    surface,
                    draw_rect,
                    hs.label,
                    self.seal_font,
                    hover=hs.id == self.hover_id,
                    visited=visited,
                )

            elif visited:

                draw_seal(surface, draw_rect, hs.label, self.seal_font, hover=False)

            elif hs.id == self.hover_id:

                draw_glow_hint(surface, wx, wy, 35, self.pulse)



        self.clouds.draw(surface, scroll)

        self.waves.draw(surface, int(paint_h * 0.82), DESIGN_WIDTH, (255, 255, 255, 60))



        title = self.hint_font.render("节气欢乐汇 · 轻触树影与灯笼", True, (70, 60, 50))

        title.set_alpha(140)

        surface.blit(title, (DESIGN_WIDTH // 2 - title.get_width() // 2, 20))



        if len(self.visited) >= TOTAL_TERMS:

            end_hint = self.hint_font.render("已览八节气 · 点击右上角印章进入结语", True, (100, 70, 50))

            end_hint.set_alpha(160)

            surface.blit(end_hint, (DESIGN_WIDTH - end_hint.get_width() - 40, 20))



        if len(self.visited) >= TOTAL_TERMS:

            end_seal_rect = pygame.Rect(DESIGN_WIDTH - 90, 20, 56, 56)

            draw_seal(surface, end_seal_rect, "终", self.seal_font, self.hover_id == "ending")



        self.transition.draw(surface)



    def _world_pos(self, logical_pos: tuple[int, int]) -> tuple[int, int]:

        return int(logical_pos[0] + self.scroll_x), logical_pos[1]



    def handle_event(self, event: pygame.event.Event) -> Optional[str]:

        if self.transition.active:

            return None



        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            pos = event.pos

            scaling = self.manager.app.scaling

            logical = scaling.screen_to_logical(pos)



            if len(self.visited) >= TOTAL_TERMS:

                end_rect = pygame.Rect(DESIGN_WIDTH - 90, 20, 56, 56)

                if end_rect.collidepoint(logical):

                    return "ending"



            wx, wy = self._world_pos(logical)

            for hs in self.hotspots:

                if hs.clickable and hs.rect.collidepoint(wx, wy):

                    self.pending_term = hs.id

                    self.transition.start_out(on_complete=self._go_term)

                    return None



            self.dragging = True

            self.drag_start = logical[0]

            self.scroll_start = self.scroll_x



        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:

            self.dragging = False



        elif event.type == pygame.MOUSEMOTION:

            pos = event.pos

            scaling = self.manager.app.scaling

            logical = scaling.screen_to_logical(pos)

            if self.dragging:

                dx = self.drag_start - logical[0]

                self.scroll_x = max(0, min(self.SCROLL_WIDTH - DESIGN_WIDTH, self.scroll_start + dx))

            else:

                wx, wy = self._world_pos(logical)

                self.hover_id = None

                for hs in self.hotspots:

                    if hs.clickable and hs.rect.collidepoint(wx, wy):

                        self.hover_id = hs.id

                        break

                if len(self.visited) >= TOTAL_TERMS:

                    end_rect = pygame.Rect(DESIGN_WIDTH - 90, 20, 56, 56)

                    if end_rect.collidepoint(logical):

                        self.hover_id = "ending"



        return None



    def _go_term(self) -> None:

        if self.pending_term:

            term_id = self.pending_term

            self.pending_term = None

            self.manager.switch("term", term_id=term_id)

            self.manager.apply_pending()

            term_scene = self.manager.current

            if term_scene:

                term_scene.transition.start_in()

