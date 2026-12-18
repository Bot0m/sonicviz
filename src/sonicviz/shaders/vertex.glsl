#version 330
// Copyright (c) 2026 Tom Perrocheau. SPDX-License-Identifier: MIT
in vec2 position;
out vec2 fragCoord;
uniform float sonic_zoom;
void main() {
    gl_Position = vec4(position, 0, 1);
    fragCoord = (position / sonic_zoom + 1.0) * 0.5;
}
