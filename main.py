import threading
import torch
import tkinter as tk
import os
from ursina import *
from diffusers import StableDiffusionPipeline
from camera import OrbitCamera
from tkinter import filedialog
from shader import phong_shader
from panda3d.core import Filename

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Use device: {device}")

# Load model Stable Diffusion
model_id = "runwayml/stable-diffusion-v1-5"
pipe = StableDiffusionPipeline.from_pretrained(model_id, dtype=torch.float32)
pipe = pipe.to(device)
pipe.safety_checker = None 

app = Ursina(vsync=True)

# Load 3D Model
pivot_node = Entity()
my_object = Entity(
    parent=pivot_node,
    model='models/vase.obj', # default
    scale=0.1,
    y=-1,
    shader=phong_shader
)

# Setup lighting
pivot = Entity()
DirectionalLight(parent=pivot, y=2, z=3, shadows=True, rotation=(45, -45, 45))
AmbientLight(color=color.rgba(100, 100, 100, 255))

# Generate Texture
def generate_texture_thread(prompt_text, entity_obj):    
    image = pipe(prompt_text, num_inference_steps=20, height=512, width=512).images[0]
    
    # Save texture
    tex_name = 'generated_texture.png'
    image.save(tex_name)
    
    # Update texture to 3D model
    def update_visual():
        new_tex = load_texture(tex_name) 
        entity_obj.texture = new_tex
    invoke(update_visual)

def on_click_generate():
    prompt = inp_field.text
    t = threading.Thread(target=generate_texture_thread, args=(prompt, my_object))
    t.start()

# Input Field
Text(text="Input texture description and click generate", y=-0.40, scale=1.0, origin=(0,0))
inp_field = InputField(x=-0.1, y=-0.45, scale=(0.4, 0.04), limit_content_to='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890 ', color=color.white, text_scale=0.5)

Button(text='Generate', color=color.azure, x=0.2, y=-0.45, scale=(0.18, 0.04), on_click=on_click_generate)

# Load Texture
def on_click_load_texture():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select texture image",
        filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.tga;*.bmp")]
    )
    root.destroy()
    
    if file_path:
        try:
            new_tex = Texture(file_path)
            my_object.texture = new_tex
        except Exception as e:
            print(f"Failed to load texture: {e}")

Button(text='Load Texture', color=color.azure, x=0.75, y=-0.45, scale=(0.18, 0.04), on_click=on_click_load_texture)

# Load Model
def on_click_load_model():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select 3D Model",
        filetypes=[("Model files", "*.obj;*.glb;*.gltf;*.bam")]
    )
    root.destroy()
    
    if file_path:
        project_dir = os.getcwd().replace('\\', '/')
        file_path_unix = file_path.replace('\\', '/')
        
        final_path = file_path_unix
        if file_path_unix.startswith(project_dir):
            final_path = os.path.relpath(file_path_unix, project_dir).replace('\\', '/')
        
        try:
            my_object.model = final_path
            
            # Reset properties
            my_object.texture = None 
            my_object.color = color.white         
            my_object.shader = phong_shader
            my_object.set_shader_input("uv_scale", Vec2(1, 1))
            my_object.set_shader_input("uv_offset", Vec2(0, 0))
        except Exception as e:
            print(f"Failed to load model: {e}")

Button(text='Load Model', color=color.azure, x=0.75, y=-0.39, scale=(0.18, 0.04), on_click=on_click_load_model)

# Camera
Text(text="Camera", x=-0.70, y=0.45, scale=1.0, origin=(-0.5, 0))

# X-axis
def update_x():
    my_object.x = slider_x.value
slider_x = Slider(min=-5, max=5, default=0, step=0.1, text='X-axis', dynamic=True, y=0.4, x=-0.70, on_value_changed=update_x)
slider_x.scale = 0.8

# Y-axis
def update_y():
    my_object.y = -1 + slider_y.value
slider_y = Slider(min=-5, max=5, default=0, step=0.1, text='Y-axis', dynamic=True, y=0.35, x=-0.70, on_value_changed=update_y)
slider_y.scale = 0.8

# Scale
def update_scale():
    val = slider_scale.value
    my_object.scale = val

slider_scale = Slider(min=0.1, max=3.0, default=0.1, step=0.1, text='Scale', dynamic=True, y=0.30, x=-0.70, on_value_changed=update_scale)
slider_scale.scale = 0.8

cam = OrbitCamera(target_entity=pivot_node)
cam.setup_camera_ui(my_object, slider_x, slider_y)

# UV Map
my_object.set_shader_input("uv_scale", Vec2(1, 1))
my_object.set_shader_input("uv_offset", Vec2(0, 0))

Text(text="Configure UV Map", x=-0.70, y=0.15, scale=1, origin=(-0.5, 0))

def configure_tiling():
    val = slider_tile.value
    my_object.set_shader_input("uv_scale", Vec2(val, val))

slider_tile = Slider(min=1, max=10, default=1, text="Texture Density", y=0.10, x=-0.70, dynamic=True, step=0.1, on_value_changed=configure_tiling)
slider_tile.scale = 0.8

def configure_shift():
    val = slider_shift.value
    current_offset_y = 0
    my_object.set_shader_input("uv_offset", Vec2(val, current_offset_y))

slider_shift = Slider(min=0, max=1, default=0, text="Texture Shift", y=0.05, x=-0.70, dynamic=True, step=0.01, on_value_changed=configure_shift)
slider_shift.scale = 0.8

def update():
    my_object.set_shader_input("camera_pos", camera.position)

app.run()