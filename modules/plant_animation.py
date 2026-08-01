import pygame
import math
import random
import os

class LeafParticle:
    def __init__(self, spawn_rect):
        self.x = random.uniform(spawn_rect.left, spawn_rect.right)
        self.y = spawn_rect.top - random.randint(0, 100) # Start above or at top
        self.speed = random.uniform(50, 150)
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-100, 100)
        self.size = random.uniform(10, 20)
        self.color = (random.randint(180, 255), random.randint(100, 150), 0, 200) # Autumn colors
        self.life = 255
        self.alive = True

    def update(self, dt):
        self.y += self.speed * dt
        self.rotation += self.rotation_speed * dt
        self.life -= 50 * dt # Fade out
        if self.life <= 0 or self.y > pygame.display.get_surface().get_height():
            self.alive = False

    def draw(self, surface):
        if self.alive:
            temp_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            pygame.draw.ellipse(temp_surface, (self.color[0], self.color[1], self.color[2], int(self.life)), temp_surface.get_rect())
            rotated_surface = pygame.transform.rotate(temp_surface, self.rotation)
            surface.blit(rotated_surface, rotated_surface.get_rect(center=(int(self.x), int(self.y))))

    def is_alive(self):
        return self.alive

class SnowParticle:
    def __init__(self, spawn_rect):
        self.x = random.uniform(spawn_rect.left, spawn_rect.right)
        self.y = spawn_rect.top - random.randint(0, 50)
        self.speed = random.uniform(20, 80)
        self.size = random.uniform(2, 5)
        self.alpha = random.uniform(100, 200)
        self.alive = True

    def update(self, dt):
        self.y += self.speed * dt
        self.alpha -= 20 * dt # Fade out slowly
        if self.alpha <= 0 or self.y > pygame.display.get_surface().get_height():
            self.alive = False

    def draw(self, surface):
        if self.alive:
            pygame.draw.circle(surface, (255, 255, 255, int(self.alpha)), (int(self.x), int(self.y)), int(self.size))

    def is_alive(self):
        return self.alive


class PlantAnimator:
    def __init__(self, season_manager):
        self.season_manager = season_manager
        self.current_season = None
        self.plant_image = None
        self.animation_details = None
        self.particles = [] # This will be a list of particle objects
        self.visual_effects = []

        # Animation state variables
        self.sway_timer = 0.0
        self.growth_amount = 0.0
        self.leaf_particles = [] # For falling leaves/petals
        self.snow_particles = [] # For snowflakes

    def load_seasonal_assets(self):
        season_name = self.season_manager.get_current_season()
        if season_name == self.current_season:
            return # Assets already loaded for this season

        self.current_season = season_name
        season_data = self.season_manager.get_season_data(season_name)

        if season_data:
            plant_info = season_data.get('plant', {})
            image_path = plant_info.get('image')
            if image_path:
                if os.path.exists(image_path): # Check if file exists
                    try:
                        self.plant_image = pygame.image.load(image_path).convert_alpha()
                    except pygame.error as e:
                        print(f"Error loading plant image {image_path}: {e}")
                        self.plant_image = None
                else:
                    print(f"Plant image file not found: {image_path}") # Log the missing file
                    self.plant_image = None
            else:
                self.plant_image = None

            self.animation_details = plant_info.get('animation_details', {})
            self.particles = season_data.get('particles', [])
            self.visual_effects = season_data.get('visual_effects', [])
            # Initialize particle systems and effect handlers here
            print(f"Loaded assets for {season_name} with plant: {plant_info.get('name')}")
        else:
            self.plant_image = None
            self.animation_details = None
            self.particles = []
            self.visual_effects = []
            print(f"No season data found for {season_name}")

    def update(self, dt):
        season_data = self.season_manager.get_season_data(self.current_season)
        if not season_data or not self.animation_details:
            return

        # Sway animation (e.g., willow, general tree sway)
        if self.animation_details.get('sway') or self.animation_details.get('leaf_shake') or self.animation_details.get('wind_effect'):
            self.sway_timer += dt * 2 # Adjust speed of sway

        # Growth animation (e.g., new buds, plum blossom)
        if self.animation_details.get('new_buds') or self.animation_details.get('plum_blossom'):
            self.growth_amount = min(1.0, self.growth_amount + dt * 0.1) # Grow over 10 seconds

        # Leaf fall animation
        if self.animation_details.get('leaves_falling'):
            # Spawn new leaf particles periodically
            if random.random() < 0.2 and len(self.leaf_particles) < 50: # Adjust spawn rate and limit
                if self.plant_image: # Ensure plant image is loaded to get a spawn rect
                    self.leaf_particles.append(LeafParticle(self.plant_image.get_rect()))

            # Update existing leaf particles
            for particle in self.leaf_particles:
                particle.update(dt)
            self.leaf_particles = [p for p in self.leaf_particles if p.is_alive()]

        # Snowfall animation
        if self.animation_details.get('snowflakes'):
            if random.random() < 0.3 and len(self.snow_particles) < 100: # Adjust spawn rate and limit
                if self.plant_image:
                    self.snow_particles.append(SnowParticle(self.plant_image.get_rect()))

            for particle in self.snow_particles:
                particle.update(dt)
            self.snow_particles = [p for p in self.snow_particles if p.is_alive()]

        # Update generic particles (if any) - currently handled by TermScene.particles

    def draw(self, surface):
        if not self.plant_image:
            return

        # Apply sway transformation
        rotated_image = self.plant_image
        if self.animation_details.get('sway') or self.animation_details.get('leaf_shake') or self.animation_details.get('wind_effect'):
            sway_angle = math.sin(self.sway_timer) * 5 # Max 5 degrees sway
            rotated_image = pygame.transform.rotate(self.plant_image, sway_angle)

        # Placeholder: draw plant image at a fixed position
        plant_rect = rotated_image.get_rect(center=(surface.get_width() // 2, surface.get_height() * 0.8))
        surface.blit(rotated_image, plant_rect)

        # Draw growth animation (e.g., new buds)
        if self.animation_details.get('new_buds') and self.growth_amount > 0:
            # Draw smaller, green circles for buds on the plant image
            # This is a simple placeholder. Real implementation would draw bud images.
            bud_color = (150, 255, 150, int(255 * self.growth_amount))
            pygame.draw.circle(surface, bud_color, (plant_rect.x + 50, plant_rect.y + 50), int(10 * self.growth_amount))

        # Draw falling leaf particles
        for particle in self.leaf_particles:
            particle.draw(surface)

        # Draw snowfall particles
        for particle in self.snow_particles:
            particle.draw(surface)

        # Apply visual effects (ink smudge, light changes, etc.)
        if "ink_smudge" in self.visual_effects:
            # Example: draw a semi-transparent ink smudge at the bottom
            ink_surface = pygame.Surface((surface.get_width(), surface.get_height() // 4), pygame.SRCALPHA)
            pygame.draw.ellipse(ink_surface, (0, 0, 0, 50), ink_surface.get_rect()) # Dark smudge
            surface.blit(ink_surface, (0, surface.get_height() - ink_surface.get_height()))
