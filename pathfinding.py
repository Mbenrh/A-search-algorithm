import heapq
import math
import pygame
import sys
import random
from typing import List, Tuple, Dict, Optional, Set

# The AStarRobot class handles the grid, positions, obstacles, and the A* algorithm logic.
class AStarRobot:
    def __init__(self, grid_size: Tuple[int, int] = (20, 25), cell_size: int = 30):
        # Initialize grid dimensions and cell size for visualization.
        self.grid_size = grid_size
        self.cell_size = cell_size
        self.width = grid_size[0] * cell_size
        self.height = grid_size[1] * cell_size
        self.reset_grid()
        
    def reset_grid(self):
        """Reset the grid to its initial state with all cells free."""
        # Create a 2D list representing the grid 
        self.grid = [[0 for _ in range(self.grid_size[0])] for _ in range(self.grid_size[1])]
        # Set fixed start and end positions.
        self.start_pos = (1, 1)
        self.end_pos = (self.grid_size[0] - 2, self.grid_size[1] - 2)
        # Use a set for efficient obstacle lookup.
        self.obstacles = set()
        
    def set_start(self, pos: Tuple[int, int]): 
        pass  
            
    def set_end(self, pos: Tuple[int, int]): 
        pass 
            
    def generate_random_obstacles(self, density: float = 0.26):  
        """Generate exactly the specified density percentage of random obstacles."""
        # Clear existing obstacles.
        self.obstacles = set()
        
        # Reset the grid to free cells.
        for y in range(self.grid_size[1]):
            for x in range(self.grid_size[0]):
                self.grid[y][x] = 0
        
        # Collect all possible positions, excluding start and end if set.
        possible_positions = []
        for y in range(self.grid_size[1]):
            for x in range(self.grid_size[0]):
                pos = (x, y)
                if pos != self.start_pos and pos != self.end_pos:
                    possible_positions.append(pos)
        
        # Calculate the exact number of obstacles based on density.
        total_cells = self.grid_size[0] * self.grid_size[1]
        num_obstacles = int(density * total_cells)
        # Ensure we don't exceed available positions.
        num_obstacles = min(num_obstacles, len(possible_positions))
        
        # Randomly shuffle and select the exact number of positions for obstacles.
        random.shuffle(possible_positions)
        for pos in possible_positions[:num_obstacles]:
            x, y = pos
            self.obstacles.add(pos)
            self.grid[y][x] = 1
                
    def is_valid_position(self, pos: Tuple[int, int]) -> bool:
        """Check if a position is within the grid boundaries."""
        x, y = pos
        return 0 <= x < self.grid_size[0] and 0 <= y < self.grid_size[1]
    
    def heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """Calculate the Euclidean distance heuristic between two points."""
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        return math.sqrt(dx * dx + dy * dy)
    
    def get_neighbors(self, pos: Tuple[int, int]) -> List[Tuple[Tuple[int, int], float]]:
        """Get valid neighboring positions with their movement costs (including diagonals)."""
        x, y = pos
        neighbors = []
        
        # Define 8 possible directions.
        directions = [
            (0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1),
            (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)),
            (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2))
        ]
        
        # Check each direction for validity and if it's free.
        for dx, dy, cost in directions:
            nx, ny = x + dx, y + dy
            if (0 <= nx < self.grid_size[0] and 0 <= ny < self.grid_size[1] and 
                self.grid[ny][nx] == 0):
                neighbors.append(((nx, ny), cost))
                
        return neighbors
    
    def find_path_with_visualization(self) -> Tuple[Optional[List[Tuple[int, int]]], Dict, Dict, Set]:
        """Run the A* algorithm and return the path along with data for visualization."""
        if not self.start_pos or not self.end_pos:
            return None, {}, {}, set()
            
        # Priority queue for open set (nodes to explore), using f-score.
        open_set = []
        heapq.heappush(open_set, (0, self.start_pos))
        
        # Dictionaries to track path reconstruction, g-scores, and f-scores.
        came_from = {}
        g_score = {self.start_pos: 0}
        f_score = {self.start_pos: self.heuristic(self.start_pos, self.end_pos)}
        # Set of visited nodes for visualization.
        visited = set([self.start_pos])
        
        while open_set:
            current_f, current = heapq.heappop(open_set)
            
            # If goal reached, reconstruct and return the path.
            if current == self.end_pos:
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(self.start_pos)
                return path[::-1], came_from, f_score, visited
            
            # Explore neighbors.
            for neighbor, cost in self.get_neighbors(current):
                tentative_g = g_score[current] + cost
                
                # Update if a better path is found.
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor, self.end_pos)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
                    visited.add(neighbor)
        
        # No path found.
        return None, came_from, f_score, visited

# The Button class represents interactive buttons in the sidebar.
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=(255, 255, 255)):
        # Initialize button properties.
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        
    def draw(self, screen, font):
        """Draw the button on the screen, changing color on hover."""
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (100, 100, 100), self.rect, 2, border_radius=8)
        
        # Render and center the button text.
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
    def handle_event(self, event):
        """Handle mouse events for hover and click detection."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered:
                return True
        return False

# The RobotVisualizer class handles the Pygame window, user interface, and visualization.
class RobotVisualizer:
    def __init__(self):
        # Initialize Pygame.
        pygame.init()
        self.cell_size = 30
        self.grid_size = (20, 25)  
        # Create the AStarRobot instance.
        self.robot = AStarRobot(self.grid_size, self.cell_size)
        
        # Calculate window dimensions 
        self.grid_width = self.grid_size[0] * self.cell_size
        self.grid_height = self.grid_size[1] * self.cell_size
        self.sidebar_width = 350
        self.width = self.grid_width + self.sidebar_width
        self.height = self.grid_height
         
        # Fonts for text rendering.
        self.font = pygame.font.Font(None, 26)
        self.small_font = pygame.font.Font(None, 20)
        self.title_font = pygame.font.Font(None, 36)
        
        # Initial state variables.
        self.mode = "obstacle" 
        self.path = None  
        self.came_from = {}   
        self.f_scores = {}   
        self.visited = set()   
        self.current_step = 0   
        self.is_animating = False   
        self.is_dragging = False 
        self.show_help = True  
        self.show_tree = False  
        
        # Color palette for consistent styling.
        self.colors = {
            'background': (248, 250, 252),
            'grid': (226, 232, 240),
            'sidebar': (255, 255, 255),
            'start': (16, 185, 129),
            'end': (239, 68, 68),
            'obstacle': (55, 65, 81),
            'path': (59, 130, 246),
            'visited': (147, 197, 253, 80),
            'current': (251, 191, 36),
            'text': (30, 41, 59),
            'text_light': (100, 116, 139),
            'button': (99, 102, 241),
            'button_hover': (79, 70, 229),
            'button_secondary': (226, 232, 240),
            'button_secondary_hover': (203, 213, 225),
            'success': (34, 197, 94),
            'info': (59, 130, 246),
            'tree': (139, 69, 19),   
        }
        
        # Set up buttons in the sidebar.
        self.setup_buttons()
        
    def setup_buttons(self):
        """Initialize buttons in the sidebar."""
        btn_x = self.grid_width + 25
        btn_width = 300
        btn_height = 45
        
        # Button to find path and animate.
        self.find_path_btn = Button(
            btn_x, 350, btn_width, btn_height,
            "Find Path & Animate", 
            self.colors['button'], self.colors['button_hover']
        )
        
        # Button to generate random obstacles.
        self.generate_btn = Button(
            btn_x, 290, btn_width, btn_height,
            "Generate Random Obstacles",
            (147, 51, 234), (126, 34, 206)
        )
        
        # Button to reset the grid.
        self.reset_btn = Button(
            btn_x, 410, btn_width, btn_height,
            " Reset Everything",
            self.colors['button_secondary'], 
            self.colors['button_secondary_hover'],
            self.colors['text']
        )
        
        # Button to toggle tree visualization.
        self.tree_btn = Button(
            btn_x, 470, btn_width, btn_height,
            "Toggle Tree Visualization",
            (101, 163, 13), (85, 138, 11)   
        )
        
    def reset_visualization(self):
        """Reset all visualization-related data."""
        self.came_from = {}
        self.f_scores = {}
        self.visited = set()
        self.current_step = 0
        self.path = None
        self.is_animating = False
        
    def draw_grid(self):
        """Draw the background grid lines."""
        grid_surface = pygame.Surface((self.grid_width, self.grid_height))
        grid_surface.fill(self.colors['background'])
        
        # Draw vertical lines.
        for x in range(self.grid_size[0] + 1):
            pygame.draw.line(grid_surface, self.colors['grid'], 
                           (x * self.cell_size, 0), 
                           (x * self.cell_size, self.grid_height), 1)
        # Draw horizontal lines.
        for y in range(self.grid_size[1] + 1):
            pygame.draw.line(grid_surface, self.colors['grid'], 
                           (0, y * self.cell_size), 
                           (self.grid_width, y * self.cell_size), 1)
        
        self.screen.blit(grid_surface, (0, 0))
    
    def draw_tree_visualization(self):
        """Draw lines representing the search tree."""
        if not self.show_tree or not self.came_from:
            return
            
        for child, parent in self.came_from.items():
            if child != self.robot.start_pos:
                # Calculate center points for line drawing.
                start_x = parent[0] * self.cell_size + self.cell_size // 2
                start_y = parent[1] * self.cell_size + self.cell_size // 2
                end_x = child[0] * self.cell_size + self.cell_size // 2
                end_y = child[1] * self.cell_size + self.cell_size // 2
                
                # Draw line and small circles at nodes.
                pygame.draw.line(self.screen, self.colors['tree'], 
                               (start_x, start_y), (end_x, end_y), 2)
                
                pygame.draw.circle(self.screen, self.colors['tree'], (start_x, start_y), 3)
                pygame.draw.circle(self.screen, self.colors['tree'], (end_x, end_y), 3)
    
    def draw_cells(self):
        """Draw all cells: visited, path, obstacles, start, end, and animation highlights."""
        # Draw tree first so it's behind other elements.
        self.draw_tree_visualization()
        
        # Draw semi-transparent overlays for visited cells.
        for pos in self.visited:
            if pos != self.robot.start_pos and pos != self.robot.end_pos:
                x, y = pos
                s = pygame.Surface((self.cell_size - 2, self.cell_size - 2), pygame.SRCALPHA)
                s.fill(self.colors['visited'])
                self.screen.blit(s, (x * self.cell_size + 1, y * self.cell_size + 1))
        
        # Draw the path with a gradient color for visual appeal.
        if self.path:
            for i, pos in enumerate(self.path):
                if i <= self.current_step:
                    if pos != self.robot.start_pos and pos != self.robot.end_pos:
                        x, y = pos
                        progress = i / max(len(self.path) - 1, 1)
                        # Interpolate color from blue to cyan.
                        r = int(59 + (34 - 59) * progress)
                        g = int(130 + (211 - 130) * progress)
                        b = int(246 + (238 - 246) * progress)
                        pygame.draw.rect(self.screen, (r, g, b),
                                       (x * self.cell_size + 2, y * self.cell_size + 2,
                                        self.cell_size - 4, self.cell_size - 4), border_radius=4)
        
        # Highlight the current animation step.
        if self.is_animating and self.path and self.current_step < len(self.path):
            pos = self.path[self.current_step]
            if pos != self.robot.start_pos and pos != self.robot.end_pos:
                x, y = pos
                pygame.draw.rect(self.screen, self.colors['current'],
                               (x * self.cell_size, y * self.cell_size,
                                self.cell_size, self.cell_size), 3, border_radius=4)
        
        # Draw obstacles as dark rectangles.
        for pos in self.robot.obstacles:
            x, y = pos
            pygame.draw.rect(self.screen, self.colors['obstacle'],
                           (x * self.cell_size + 1, y * self.cell_size + 1,
                            self.cell_size - 2, self.cell_size - 2), border_radius=3)
        
        # Draw start position as green circle with 'S'.
        if self.robot.start_pos:
            x, y = self.robot.start_pos
            center = (x * self.cell_size + self.cell_size // 2,
                     y * self.cell_size + self.cell_size // 2)
            pygame.draw.circle(self.screen, self.colors['start'], center, self.cell_size // 2 - 4)
            text = self.font.render('S', True, (255, 255, 255))
            text_rect = text.get_rect(center=center)
            self.screen.blit(text, text_rect)
        
        # Draw end position as red circle with 'E'.
        if self.robot.end_pos:
            x, y = self.robot.end_pos
            center = (x * self.cell_size + self.cell_size // 2,
                     y * self.cell_size + self.cell_size // 2)
            pygame.draw.circle(self.screen, self.colors['end'], center, self.cell_size // 2 - 4)
            text = self.font.render('E', True, (255, 255, 255))
            text_rect = text.get_rect(center=center)
            self.screen.blit(text, text_rect)
    
    def draw_sidebar(self):
        """Draw the sidebar with controls, buttons, and stats."""
        # Fill sidebar background.
        sidebar_rect = pygame.Rect(self.grid_width, 0, self.sidebar_width, self.height)
        pygame.draw.rect(self.screen, self.colors['sidebar'], sidebar_rect)
        pygame.draw.line(self.screen, self.colors['grid'], 
                        (self.grid_width, 0), (self.grid_width, self.height), 2)
        
        x = self.grid_width + 25
        y = 20

        # Draw placement mode selection.
        mode_label = self.font.render("Placement Mode", True, self.colors['text'])
        self.screen.blit(mode_label, (x, y))
        y += 35
        
        modes = [
            ("obstacle", "Obstacle", self.colors['obstacle'])
        ]
        
        mode_width = 95
        for i, (mode_id, text, color) in enumerate(modes):
            mode_x = x + i * (mode_width + 5)
            mode_rect = pygame.Rect(mode_x, y, mode_width, 65)
            
            is_selected = self.mode == mode_id
            border_color = color if is_selected else self.colors['grid']
            bg_color = (*color[:3], 30) if is_selected else self.colors['background']
            
            # Draw background.
            s = pygame.Surface((mode_width, 65), pygame.SRCALPHA)
            s.fill(bg_color)
            self.screen.blit(s, (mode_x, y))
            
            # Draw border.
            pygame.draw.rect(self.screen, border_color, mode_rect, 3 if is_selected else 2, border_radius=8)
            
            # Draw indicator shape.
            center_x = mode_x + mode_width // 2
            center_y = y + 25
            if mode_id in ["start", "end"]:
                pygame.draw.circle(self.screen, color, (center_x, center_y), 12)
            else:
                pygame.draw.rect(self.screen, color, (center_x - 12, center_y - 12, 24, 24), border_radius=3)
            
            # Draw mode text.
            mode_text = self.small_font.render(text, True, self.colors['text'])
            text_rect = mode_text.get_rect(center=(center_x, y + 52))
            self.screen.blit(mode_text, text_rect)
        
        y += 85
        
        # Draw generate button.
        self.generate_btn.rect.y = y
        self.generate_btn.draw(self.screen, self.font)
        y += 60
        
        # Draw find path button (always enabled since start/end are fixed).
        self.find_path_btn.rect.y = y
        self.find_path_btn.draw(self.screen, self.font)
        y += 60
        
        # Draw reset button.
        self.reset_btn.rect.y = y
        self.reset_btn.draw(self.screen, self.font)
        y += 60
        
        # Draw tree toggle button.
        self.tree_btn.rect.y = y
        self.tree_btn.draw(self.screen, self.font)
        y += 70 
            
    def handle_click(self, pos: Tuple[int, int]):
        """Handle single mouse clicks for placing obstacles only."""
        x, y = pos
        
        # If click is in the grid area.
        if x < self.grid_width:
            grid_x = x // self.cell_size
            grid_y = y // self.cell_size
            
            if self.mode == "obstacle":
                if (grid_x, grid_y) != self.robot.start_pos and (grid_x, grid_y) != self.robot.end_pos:
                    # Toggle obstacle
                    if (grid_x, grid_y) in self.robot.obstacles:
                        self.robot.obstacles.remove((grid_x, grid_y))
                        self.robot.grid[grid_y][grid_x] = 0
                    else:
                        self.robot.obstacles.add((grid_x, grid_y))
                        self.robot.grid[grid_y][grid_x] = 1
                    self.reset_visualization()
    
    def handle_drag(self, pos: Tuple[int, int]):
        """Handle mouse dragging for drawing multiple obstacles."""
        x, y = pos
        
        # Drag to place obstacles in grid.
        if x < self.grid_width and self.mode == "obstacle":
            grid_x = x // self.cell_size
            grid_y = y // self.cell_size
            
            if (0 <= grid_x < self.grid_size[0] and 0 <= grid_y < self.grid_size[1]):
                if ((grid_x, grid_y) != self.robot.start_pos and 
                    (grid_x, grid_y) != self.robot.end_pos):
                    self.robot.obstacles.add((grid_x, grid_y))
                    self.robot.grid[grid_y][grid_x] = 1
                    self.reset_visualization()
    
    def find_path_and_animate(self):
        """Find the path using A* and start the animation if found."""
        # Run A* and get results.
        self.path, self.came_from, self.f_scores, self.visited = self.robot.find_path_with_visualization()
        
        if self.path:
            self.current_step = 0
            self.is_animating = True
        else:
            # Display "No path found" message temporarily.
            font = pygame.font.Font(None, 32)
            text = font.render("No path found!", True, (239, 68, 68))
            text_rect = text.get_rect(center=(self.grid_width // 2, self.grid_height // 2))
            
            s = pygame.Surface((text_rect.width + 40, text_rect.height + 20), pygame.SRCALPHA)
            s.fill((255, 255, 255, 240))
            self.screen.blit(s, (text_rect.x - 20, text_rect.y - 10))
            pygame.draw.rect(self.screen, (239, 68, 68), 
                           (text_rect.x - 20, text_rect.y - 10, text_rect.width + 40, text_rect.height + 20),
                           3, border_radius=8)
            self.screen.blit(text, text_rect)
            pygame.display.flip()
            pygame.time.wait(2000)
    
    def update_animation(self):
        """Advance the animation by one step along the path."""
        if self.is_animating and self.path:
            if self.current_step < len(self.path) - 1:
                self.current_step += 1
            else:
                self.is_animating = False
    
    def run(self):
        """Main loop for handling events, updates, and rendering."""
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("A* Pathfinding Robot - Fixed Start/End")
        
        clock = pygame.time.Clock()
        running = True
        animation_timer = 0
        animation_delay = 100  
        
        while running:
            dt = clock.tick(60)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:   
                        self.is_dragging = True
                        self.handle_click(event.pos)
                        
                        # Check clicks on mode selection buttons.
                        modes_y = 155
                        x_offset = self.grid_width + 25
                        for i, mode in enumerate(["obstacle"]):
                            mode_rect = pygame.Rect(x_offset + i * 100, modes_y, 95, 65)
                            if mode_rect.collidepoint(event.pos):
                                self.mode = mode
                        
                        # Handle button clicks.
                        if self.generate_btn.handle_event(event):
                            self.robot.generate_random_obstacles()
                            self.reset_visualization()
                        
                        if self.find_path_btn.handle_event(event):
                            self.find_path_and_animate()
                        
                        if self.reset_btn.handle_event(event):
                            self.robot.reset_grid()
                            self.reset_visualization()
                            self.mode = "obstacle"
                            self.show_help = True
                            self.show_tree = False
                            
                        if self.tree_btn.handle_event(event):
                            self.show_tree = not self.show_tree
                
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.is_dragging = False
                
                elif event.type == pygame.MOUSEMOTION:
                    if self.is_dragging:
                        self.handle_drag(event.pos)
                    
                    # Update hover states for buttons.
                    self.generate_btn.handle_event(event)
                    self.find_path_btn.handle_event(event)
                    self.reset_btn.handle_event(event)
                    self.tree_btn.handle_event(event)
            
            # Update animation timer.
            if self.is_animating:
                animation_timer += dt
                if animation_timer >= animation_delay:
                    animation_timer = 0
                    self.update_animation()
            
            # Render the frame.
            self.screen.fill(self.colors['background'])
            self.draw_grid()
            self.draw_cells()
            self.draw_sidebar()
            
            pygame.display.flip()
        
        # Clean up on exit.
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    # Create and run the visualizer.
    visualizer = RobotVisualizer()
    visualizer.run()