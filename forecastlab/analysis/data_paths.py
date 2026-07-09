"""Path helpers for ForecastLab analyses."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ForecastLabPaths:
    """Resolved input and output locations for ForecastLab scripts."""

    repo_root: Path
    data_root: Path
    outputs: Path
    frontend_data: Path

    @property
    def kalshi_markets(self) -> Path:
        """Kalshi market parquet directory."""
        return self.data_root / "kalshi" / "markets"

    @property
    def kalshi_trades(self) -> Path:
        """Kalshi trade parquet directory."""
        return self.data_root / "kalshi" / "trades"

    @property
    def polymarket_markets(self) -> Path:
        """Polymarket market parquet directory."""
        return self.data_root / "polymarket" / "markets"

    @property
    def polymarket_trades(self) -> Path:
        """Polymarket trade parquet directory."""
        return self.data_root / "polymarket" / "trades"


def repo_root() -> Path:
    """Return the repository root from this utility module location."""
    return Path(__file__).resolve().parents[2]


def resolve_paths(data_root: str | Path = "data") -> ForecastLabPaths:
    """Build canonical ForecastLab paths.

    Args:
        data_root: Root data directory, absolute or relative to the repository.

    Returns:
        ForecastLabPaths with output directories created.
    """
    root = repo_root()
    data_path = Path(data_root)
    if not data_path.is_absolute():
        data_path = root / data_path

    outputs = root / "forecastlab" / "outputs"
    frontend_data = root / "forecastlab" / "frontend_data"
    outputs.mkdir(parents=True, exist_ok=True)
    frontend_data.mkdir(parents=True, exist_ok=True)
    return ForecastLabPaths(root, data_path, outputs, frontend_data)


def parquet_files(directory: Path) -> list[Path]:
    """Return sorted parquet files from a directory."""
    if not directory.exists():
        return []
    return sorted(directory.glob("*.parquet"))
