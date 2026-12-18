// Derived from CAVA 1.0.0 (MIT); see licenses/CAVA-MIT.txt.
// SonicViz adaptations: background/alpha (Northern Lights), gradient bounds (Winamp).
#version 330

in vec2 fragCoord;
out vec4 fragColor;

// bar values. defaults to left channels first (low to high), then right (high to low).
uniform float bars[512];

uniform int bars_count;    // number of bars (left + right) (configurable)

uniform vec3 u_resolution; // window resolution, not used here

//colors, configurable in cava config file
uniform vec3 bg_color; // background color(r,g,b) (0.0 - 1.0), not used here
uniform vec3 fg_color; // foreground color, not used here

uniform int gradient_count;
uniform vec3 gradient_colors[8];

void main()
{
    // find which bar to use based on where we are on the x axis
    int bar = int(bars_count * fragCoord.x);

    float bar_y = 1.0 - abs((fragCoord.y - 0.5)) * 2.0;
    float y = (bars[bar]) * bar_y;

    float bar_x = (fragCoord.x - float(bar) / float(bars_count)) * bars_count;
    float bar_r = 1.0 - abs((bar_x - 0.5)) * 2;

    bar_r = bar_r * bar_r * 2;

    // set color
    float light = clamp(y * bar_r, 0.0, 1.0);
    float t = clamp(fragCoord.x, 0.0, 0.999) * (gradient_count - 1);
    int c = clamp(int(t), 0, gradient_count - 2);
    vec3 col = mix(gradient_colors[c], gradient_colors[c+1], fract(t));
    fragColor = vec4(mix(bg_color, col, light), 1.0);
}
