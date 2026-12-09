# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

def register_default_strokes(registry, engine):

    e = engine.engine  # draw_strokes instance

    @registry.register("dian")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_dian(svg, stroke, conn, size, **kw)

    @registry.register("longdian")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_longdian(svg, stroke, conn, size, **kw)

    @registry.register("heng")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_heng(svg, stroke, conn, size, **kw)

    @registry.register("shu")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_shu(svg, stroke, conn, size, **kw)

    @registry.register("pie")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_pie(svg, stroke, conn, size, **kw)

    @registry.register("na")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_na(svg, stroke, conn, size, **kw)

    @registry.register("heng-zhe")
    @registry.register("heng-shu")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_heng_shu(svg, stroke, conn, size, **kw)

    @registry.register("heng-zhe-gou")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_heng_shu_gou(svg, stroke, conn, size, **kw)

    @registry.register("heng-pie")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_heng_pie(svg, stroke, conn, size, **kw)

    @registry.register("heng-zhe-heng-gou")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_heng_shu_heng_gou(svg, stroke, conn, size, **kw)

    @registry.register("heng-zhe-wan-gou")
    def _(svg, stroke, conn, size, **kw):
        return e.draw_heng_zhe_wan_gou(svg, stroke, conn, size, **kw)
       