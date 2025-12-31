from ursina import *
import math

class OrbitCamera(Entity):
    def __init__(self, target_entity, **kwargs):
        super().__init__(**kwargs)
        self.target = target_entity
        self.distance = 16
        self.rotation_h = 0
        self.rotation_v = 20
        
        camera.position = (0, 0, -self.distance)
        camera.look_at(self.target)

    def input(self, key):
        # Zoom In/Out
        if key == 'scroll up':
            self.distance -= 1
        if key == 'scroll down':
            self.distance += 1
        
        # Limit Zoom
        self.distance = clamp(self.distance, 2, 15)

    def update(self):
        # RMB -> Move Camera
        if mouse.right:
            self.rotation_h += mouse.velocity[0] * 100
            self.rotation_v += mouse.velocity[1] * 100

        # Limit Vertical Rotation
        self.rotation_v = clamp(self.rotation_v, -80, 80)

        # Convert Degree to Radian
        rad_h = math.radians(self.rotation_h)
        rad_v = math.radians(self.rotation_v)

        # X = sin(horizontal) * cos(vertikal)
        new_x = self.target.x + self.distance * math.sin(rad_h) * math.cos(rad_v)
        new_y = self.target.y + self.distance * math.sin(rad_v)
        new_z = self.target.z - self.distance * math.cos(rad_h) * math.cos(rad_v)

        # Apply position to camera
        camera.position = (new_x, new_y, new_z)
        
        # Force camera to look at target
        camera.look_at(self.target)

    def reset_view(self):
        self.distance = 16
        self.rotation_h = 0
        self.rotation_v = 0
        camera.rotation_z = 0
        self.update()

    def setup_camera_ui(self, object_entity, slider_x, slider_y):
        def on_click_reset_cam():
            slider_x.value = 0
            slider_y.value = 0
            
            object_entity.x = 0
            object_entity.y = -1 
            object_entity.rotation = (0,0,0)
            
            self.reset_view()
            invoke(self.reset_view, delay=0.1)

        Button(text='Reset Camera', color=color.azure, x=-0.65, y=0.23, scale=(0.18, 0.04), on_click=on_click_reset_cam)