import pygame
import threading
import time
from pynput.mouse import Controller
from tracker import MouseTracker

def start_live_view(output_file="mouse_data.csv", width=1000, height=800):
    # Start the tracker in the background
    print(f"Starting background tracker, saving to {output_file}...")
    tracker = MouseTracker(output_file)
    tracker.start()

    pygame.init()
    
    # Try to get desktop size to scale the coordinates properly
    infoObject = pygame.display.Info()
    screen_w, screen_h = infoObject.current_w, infoObject.current_h
    # Fallback to standard 1080p if infoObject fails
    if screen_w == 0: screen_w = 1920
    if screen_h == 0: screen_h = 1080

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Live Mouse Tracking Visualizer")

    # We will use two surfaces: one for lines, one for heatmap
    path_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    heatmap_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    clock = pygame.time.Clock()
    mouse_controller = Controller()
    
    running = True
    last_pos = None

    # Colors
    BG_COLOR = (20, 20, 30)
    LINE_COLOR = (0, 255, 255, 150)  # Cyan, slightly transparent
    
    print("Live view started. Move your mouse around. Close the window to stop.")

    # A background thread to periodically flush tracker data to disk
    def flusher():
        while running:
            time.sleep(2)
            tracker.flush_data()
            
    threading.Thread(target=flusher, daemon=True).start()

    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # Get global mouse position
            global_pos = mouse_controller.position
            
            # Map global position to window coordinates
            draw_x = int((global_pos[0] / screen_w) * width)
            draw_y = int((global_pos[1] / screen_h) * height)
            
            current_pos = (draw_x, draw_y)

            # Draw heatmap dot (soft circle, very low alpha)
            # We use a radial gradient or just a soft circle.
            pygame.draw.circle(heatmap_surface, (255, 100, 0, 2), current_pos, 15)
            
            # Draw path line
            if last_pos is not None:
                # Calculate distance to avoid drawing lines when the mouse teleports (e.g. multiple monitors)
                dist = ((current_pos[0] - last_pos[0])**2 + (current_pos[1] - last_pos[1])**2)**0.5
                if dist < width / 2:  # arbitrary threshold to prevent huge jumps
                    pygame.draw.line(path_surface, LINE_COLOR, last_pos, current_pos, 2)

            last_pos = current_pos

            # Render everything
            screen.fill(BG_COLOR)
            screen.blit(heatmap_surface, (0, 0))
            screen.blit(path_surface, (0, 0))
            
            pygame.display.flip()
            clock.tick(60) # 60 FPS update
            
    except KeyboardInterrupt:
        pass
    finally:
        print("Stopping live view...")
        running = False
        tracker.stop()
        pygame.quit()

if __name__ == "__main__":
    start_live_view()
