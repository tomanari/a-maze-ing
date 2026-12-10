"""Module responsible for rendering the maze with a festive theme."""

import shutil
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mazegen.cell import Cell


class TerminalRenderer:
    """Renders the maze and menu with a festive Christmas look."""

    _BOX_WIDTH: int = 36
    _RESET: str = "\033[0m"
    _RED: str = "\033[1;91m"
    _GREEN: str = "\033[1;92m"
    _GOLD: str = "\033[1;93m"
    _ICE: str = "\033[1;96m"
    _CANDY: str = "\033[1;95m"
    _SNOW: str = "\033[1;97m"
    _PATH: str = "\033[1;97m"

    def __init__(self) -> None:
        """Initialize the renderer flags and festive palettes."""
        self.show_path: bool = True
        self.color_index: int = 0
        self.palettes: list[str] = [
            "\033[1;38;2;255;0;0m",      # Christmas Red (0)
            "\033[1;38;2;0;170;60m",     # Pine Green (1)
            "\033[1;38;2;255;215;0m",    # Gold (2)
            "\033[1;38;2;100;200;255m",  # Ice Blue (3)
            "\033[1;38;2;255;105;180m",  # Candy Cane (4)
        ]
        self.palette_names: list[str] = [
            "CHRISTMAS RED",
            "PINE GREEN",
            "GOLD",
            "ICE BLUE",
            "CANDY CANE",
        ]

    def toggle_path(self) -> None:
        """Toggle the shortest path display on or off."""
        self.show_path = not self.show_path

    def rotate_colors(self) -> None:
        """Rotate to the next festive palette for walls and paths."""
        self.color_index = (self.color_index + 1) % len(self.palettes)

    def _status_label(self, enabled: bool) -> str:
        """Format a festive ON/OFF label for a status flag.

        Args:
            enabled: Current state of the flag.

        Returns:
            A colored ON or OFF label string.
        """
        if enabled:
            return f"{self._GREEN}ON{self._RESET}"
        return f"{self._RED}OFF{self._RESET}"

    def _build_header(self) -> str:
        """Build the boxed festive title shown above the maze.

        Returns:
            A three-line string with the holiday application header.
        """
        bar = "═" * self._BOX_WIDTH
        content = ">> A-MAZE-ING // FESTIVE PROTOCOL"
        pad = self._BOX_WIDTH - len(content)
        left = pad // 2
        right = pad - left
        return (
            f"{self._GREEN}╔{bar}╗{self._RESET}\n"
            f"{self._GREEN}║{self._RESET}{' ' * left}"
            f"{self._RED}>> {self._SNOW}A-MAZE-ING"
            f"{self._RED} // {self._GOLD}FESTIVE PROTOCOL"
            f"{self._RESET}{' ' * right}{self._GREEN}║{self._RESET}\n"
            f"{self._GREEN}╚{bar}╝{self._RESET}"
        )

    def _build_maze_lines(
        self,
        grid: list[list["Cell"]],
        wall_color: str,
        entry: tuple[int, int] | None = None,
        exit_pos: tuple[int, int] | None = None,
        path_set: set[tuple[int, int]] | None = None,
        head: tuple[int, int] | None = None,
    ) -> list[str]:
        """Build and return the text lines representing the maze.

        Args:
            grid: 2D grid matrix of Cell objects for the maze.
            wall_color: ANSI color string for the walls.
            entry: Optional (x, y) coordinates of the maze entry.
            exit_pos: Optional (x, y) coordinates of the maze exit.
            path_set: Optional set of coordinates for the path.
            head: Optional (x, y) coordinates of the generation head.

        Returns:
            List of formatted strings representing lines of the maze.
        """
        height = len(grid)
        width = len(grid[0])
        lines: list[str] = []

        path_color = self._PATH

        for y in range(height):
            row_top: list[str] = [f"{wall_color}╬{self._RESET}"]
            for x in range(width):
                cell = grid[y][x]
                if cell.has_wall(1):
                    row_top.append(f"{wall_color}══{self._RESET}")
                elif (
                    y > 0
                    and path_set
                    and (x, y) in path_set
                    and (x, y - 1) in path_set
                ):
                    row_top.append(f"{path_color}██{self._RESET}")
                else:
                    row_top.append("  ")
                row_top.append(f"{wall_color}╬{self._RESET}")
            lines.append("".join(row_top))

            row_mid: list[str] = [
                f"{wall_color}║{self._RESET}"
                if grid[y][0].has_wall(8)
                else " "
            ]
            for x in range(width):
                cell = grid[y][x]
                coord = (x, y)

                if coord == head:
                    content = f"{self._ICE}❄️{self._RESET}"
                elif coord == entry:
                    content = f"{self._GREEN}🎄{self._RESET}"
                elif coord == exit_pos:
                    content = f"{self._RED}🎅{self._RESET}"
                elif cell.is_pattern_42:
                    content = f"{self._GOLD}🎁{self._RESET}"
                elif path_set and coord in path_set:
                    content = f"{path_color}██{self._RESET}"
                else:
                    content = "  "

                row_mid.append(content)
                if cell.has_wall(2):
                    row_mid.append(f"{wall_color}║{self._RESET}")
                elif (
                    x < width - 1
                    and path_set
                    and (x, y) in path_set
                    and (x + 1, y) in path_set
                ):
                    row_mid.append(f"{path_color}█{self._RESET}")
                else:
                    row_mid.append(" ")
            lines.append("".join(row_mid))

        row_bot: list[str] = [f"{wall_color}╬{self._RESET}"]
        for x in range(width):
            cell = grid[height - 1][x]
            if cell.has_wall(4):
                row_bot.append(f"{wall_color}══{self._RESET}")
            else:
                row_bot.append("  ")
            row_bot.append(f"{wall_color}╬{self._RESET}")
        lines.append("".join(row_bot))

        return lines

    def clear_screen(self) -> None:
        """Clear the terminal screen and hide the cursor."""
        sys.stdout.write("\033[H\033[2J\033[3J\033[?25l")
        sys.stdout.flush()

    def render_generation(
        self,
        grid: list[list["Cell"]],
        head: tuple[int, int],
    ) -> None:
        """Render an animation frame during maze generation.

        Args:
            grid: 2D grid matrix of Cell objects for the maze.
            head: Current (x, y) coordinates of the carving head.
        """
        height = len(grid)
        if height == 0:
            return

        width = len(grid[0])
        if width == 0:
            return

        wall_color = self.palettes[self.color_index]
        maze_lines = self._build_maze_lines(
            grid=grid,
            head=head,
            wall_color=wall_color,
        )

        term_lines = shutil.get_terminal_size().lines
        header = self._build_header()
        footer_status = (
            f"{self._CANDY}>> decking the corridors..."
            f"{self._RESET}"
        )

        total_needed = len(maze_lines) + 3
        if total_needed <= term_lines:
            visible_lines = maze_lines
        else:
            avail = max(5, term_lines - 4)
            head_line_idx = 2 * head[1] + 1
            start = max(
                0,
                min(len(maze_lines) - avail, head_line_idx - avail // 2),
            )
            visible_lines = maze_lines[start:start + avail]

        frame_parts = [
            "\033[H\033[?25l",
            header + "\033[K",
            *(line + "\033[K" for line in visible_lines),
            "\033[K",
            footer_status + "\033[K",
        ]
        sys.stdout.write("\n".join(frame_parts) + "\033[J")
        sys.stdout.flush()

    def render(
        self,
        grid: list[list["Cell"]],
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        path: list[tuple[int, int]] | None = None,
        animate: bool = True,
    ) -> None:
        """Render the completed maze with the festive menu.

        Args:
            grid: 2D grid matrix of Cell objects for the maze.
            entry: (x, y) coordinates of the maze entry point.
            exit_pos: (x, y) coordinates of the maze exit point.
            path: List of coordinates representing the solution path.
            animate: Whether maze generation animation is enabled.
        """
        height = len(grid)
        width = len(grid[0]) if height > 0 else 0

        if width == 0 or height == 0:
            print("Empty maze grid.")
            return

        wall_color = self.palettes[self.color_index]
        palette = self.palette_names[self.color_index]
        path_set = set(path) if (self.show_path and path) else set()

        maze_lines = self._build_maze_lines(
            grid=grid,
            wall_color=wall_color,
            entry=entry,
            exit_pos=exit_pos,
            path_set=path_set,
        )

        path_label = self._status_label(self.show_path)
        anim_label = self._status_label(animate)
        menu_items = [
            f"{self._RED}[1]{self._RESET} Regenerate maze",
            f"{self._RED}[2]{self._RESET} Show/Hide solution path",
            f"{self._RED}[3]{self._RESET} Rotate festive palette",
            f"{self._RED}[4]{self._RESET} Toggle animation",
            f"{self._RED}[5]{self._RESET} Quit",
        ]
        output_parts = [
            "\033[H\033[2J\033[3J\033[?25h",
            self._build_header(),
            *maze_lines,
            f"\nPath display: {path_label}",
            f"Animation: {anim_label}",
            f"Palette: {wall_color}{palette}{self._RESET}",
            f"\n{self._GREEN}>> MENU{self._RESET}",
            *menu_items,
        ]
        sys.stdout.write("\n".join(output_parts) + "\n")
        sys.stdout.flush()
