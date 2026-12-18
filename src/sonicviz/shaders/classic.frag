#version 330
// Original SonicViz block spectrum. Copyright (c) 2026 Tom Perrocheau. MIT.
in vec2 fragCoord;
out vec4 fragColor;
uniform float bars[512];
uniform int bars_count;
uniform float sonic_thickness;
uniform vec3 bg_color;
uniform int gradient_count;
uniform vec3 gradient_colors[8];
void main() {
    if(any(lessThan(fragCoord,vec2(0))) || any(greaterThanEqual(fragCoord,vec2(1)))) {
        fragColor=vec4(bg_color,1); return;
    }
    float x=fragCoord.x * bars_count;
    int i=min(int(x),bars_count-1);
    float rows=40.0 / sonic_thickness;
    float level=floor(fragCoord.y*rows)/rows;
    float t=clamp(fragCoord.y,0.0,0.999)*(gradient_count-1);
    int c=clamp(int(t),0,gradient_count-2);
    vec3 color=mix(gradient_colors[c],gradient_colors[c+1],fract(t));
    bool filled=level<bars[i] && fract(x)<0.82 && fract(fragCoord.y*rows)<0.78;
    fragColor=vec4(filled?color:bg_color,1);
}
