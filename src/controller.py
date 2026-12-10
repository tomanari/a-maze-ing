"""Module responsible for managing the game loop and user interactions."""

from mazegen.generator import MazeGenerator, StepCallback
from src.config_parser import ConfigData, ConfigParser
from src.exporter import MazeExporter
from src.renderer import TerminalRenderer


class GameController:
    """Manages configuration, generation, export, and the interactive loop."""

    def __init__(self, config_path: str) -> None:
        """Initialize the game controller with configuration and components.

        Args:
            config_path: Path to the configuration file.
        """
        self.config_path: str = config_path
        parser = ConfigParser(config_path)
        self.config: ConfigData = parser.parse()

        self.renderer: TerminalRenderer = TerminalRenderer()
        self.exporter: MazeExporter = MazeExporter(self.config.output_file)
        self.generator: MazeGenerator | None = None

    def _generate_and_export(
        self,
        seed: int | None,
        step_callback: StepCallback | None = None,
    ) -> tuple[list[tuple[int, int]], str]:
        """Generate a new maze, export it to disk, and return the solution.

        Args:
            seed: Optional random seed for maze generation.
            step_callback: Optional callback invoked during generation steps.

        Returns:
            Tuple containing the list of solution coordinates and path string.
        """
        if self.config.animate and step_callback is not None:
            self.renderer.clear_screen()

        active_callback = step_callback if self.config.animate else None
        self.generator = MazeGenerator(
            width=self.config.width,
            height=self.config.height,
            entry=self.config.entry,
            exit_pos=self.config.exit,
            perfect=self.config.perfect,
            seed=seed,
        )
        grid = self.generator.generate(step_callback=active_callback)
        path_coords, path_str = self.generator.get_solution()

        self.exporter.export(
            grid,
            self.config.entry,
            self.config.exit,
            path_str,
        )
        return path_coords, path_str

    def toggle_animation(self) -> None:
        """Toggle the maze generation animation between ON and OFF."""
        self.config.animate = not self.config.animate

    def run(self, step_callback: StepCallback | None = None) -> None:
        """Run the main interactive menu loop for the maze application.

        Args:
            step_callback: Optional callback for generation animation.
        """
        path_coords, _ = self._generate_and_export(
            self.config.seed,
            step_callback=step_callback,
        )

        while True:
            if self.generator is not None:
                self.renderer.render(
                    grid=self.generator.grid,
                    entry=self.config.entry,
                    exit_pos=self.config.exit,
                    path=path_coords,
                    animate=self.config.animate,
                )

            try:
                prompt = "\n\033[1;95m>>\033[0m Choice (1-5): "
                choice = input(prompt).strip()
            except (KeyboardInterrupt, EOFError):
                break

            if choice == "1":
                path_coords, _ = self._generate_and_export(
                    None,
                    step_callback=step_callback,
                )
            elif choice == "2":
                self.renderer.toggle_path()
            elif choice == "3":
                self.renderer.rotate_colors()
            elif choice == "4":
                self.toggle_animation()
                path_coords, _ = self._generate_and_export(
                    None,
                    step_callback=step_callback,
                )
            elif choice == "5":
                break
