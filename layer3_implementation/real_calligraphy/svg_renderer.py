# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from xml.etree.ElementTree import Element, SubElement, ElementTree

class SVGRenderer:
    
    def render_ink(self,svg_group, samples, params=None, default_opacity=0.8, default_color="black"):
        """
        Render gesture samples as ink dots in SVG using width/pressure/ink from params.
        """
        # fallback width if no params provided
        ws = {"start": 2.0, "peak": 2.5, "end": 1.0}  
        pressures = {"start": 0.6, "peak": 0.8, "end": 0.3}

        if params is not None:
            ws = {
                "start": params.get("width_start", ws["start"]),
                "peak": params.get("width_peak", ws["peak"]),
                "end": params.get("width_end", ws["end"])
            }
            pressures = {
                "start": params.get("pressure_start", pressures["start"]),
                "peak": params.get("pressure_peak", pressures["peak"]),
                "end": params.get("pressure_end", pressures["end"])
            }

        n = len(samples)
        for i, s in enumerate(samples):
            t = i / max(1, n - 1)  # normalized 0~1 along stroke
            # simple quadratic interpolation: start → peak → end
            if t < 0.5:
                width = ws["start"] + (ws["peak"] - ws["start"]) * (t / 0.5)
                opacity = pressures["start"] + (pressures["peak"] - pressures["start"]) * (t / 0.5)
            else:
                width = ws["peak"] + (ws["end"] - ws["peak"]) * ((t - 0.5) / 0.5)
                opacity = pressures["peak"] + (pressures["end"] - pressures["peak"]) * ((t - 0.5) / 0.5)

            SubElement(
                svg_group,
                "circle",
                cx=f"{s['x']:.2f}",
                cy=f"{s['y']:.2f}",
                r=f"{width / 2:.2f}",       # radius = half width
                fill=default_color,
                opacity=f"{opacity:.3f}"
            ) 
