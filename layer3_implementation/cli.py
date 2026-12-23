"""Command-line compiler for Layer-2 calligraphy notation descriptions."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import argparse
from .instance import load_description, compile_instance, save_instance

def main():
    parser = argparse.ArgumentParser(description="Compile calligraphy notation to a machine instance.")
    parser.add_argument("input", help="Layer-2 character description JSON")
    parser.add_argument("-o", "--output", required=True, help="Output machine-instance JSON")
    parser.add_argument("--canvas", type=int, default=1024)
    args = parser.parse_args()
    instance = compile_instance(load_description(args.input), canvas_px=args.canvas)
    save_instance(instance, args.output)
    print("Generated machine instance:", instance["instance_id"])

if __name__ == "__main__":
    main()
