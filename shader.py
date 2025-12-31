from ursina import Shader

phong_shader = Shader(language=Shader.GLSL, vertex='''
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;

in vec4 p3d_Vertex;
in vec3 p3d_Normal;
in vec2 p3d_MultiTexCoord0;

out vec2 texcoord;
out vec3 world_normal;
out vec3 world_pos;

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    texcoord = p3d_MultiTexCoord0;
    
    // Transformasi Normal & Posisi ke World Space untuk perhitungan cahaya
    world_normal = normalize(mat3(p3d_ModelMatrix) * p3d_Normal);
    world_pos = (p3d_ModelMatrix * p3d_Vertex).xyz;
}
''',
fragment='''
#version 140
uniform sampler2D p3d_Texture0;
uniform vec3 camera_pos;
uniform vec4 p3d_ColorScale;

uniform vec2 uv_scale;  // Untuk tiling (perulangan pola)
uniform vec2 uv_offset; // Untuk menggeser posisi

in vec2 texcoord;
in vec3 world_normal;
in vec3 world_pos;
out vec4 fragColor;

void main() {
    // MANIPULASI KOORDINAT UV
    // Rumus: UV_Baru = (UV_Lama * Scale) + Offset
    vec2 tiled_uv = (texcoord * uv_scale) + uv_offset;

    // Ambil warna berdasarkan UV baru
    vec3 lightPos = vec3(5.0, 10.0, -10.0);
    vec3 lightColor = vec3(1.0, 1.0, 1.0);
    vec3 objectColor = texture(p3d_Texture0, tiled_uv).rgb * p3d_ColorScale.rgb;

    // Phong Lighting
    
    // A. Ambient (Cahaya Dasar)
    float ambientStrength = 0.3;
    vec3 ambient = ambientStrength * lightColor;

    // B. Diffuse (Cahaya Menyebar)
    vec3 norm = normalize(world_normal);
    vec3 lightDir = normalize(lightPos - world_pos);
    float diff = max(dot(norm, lightDir), 0.0);
    vec3 diffuse = diff * lightColor;

    // C. Specular (Kilauan)
    float specularStrength = 0.5;
    vec3 viewDir = normalize(camera_pos - world_pos);
    vec3 reflectDir = reflect(-lightDir, norm);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), 32); // Shininess = 32
    vec3 specular = specularStrength * spec * lightColor;

    // Gabungkan Semua
    vec3 result = (ambient + diffuse + specular) * objectColor;
    fragColor = vec4(result, 1.0);
}
''')