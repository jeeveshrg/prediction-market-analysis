"""Path and parquet helpers for ForecastLab analyses."""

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
        """Return the Kalshi market parquet directory."""
        return self.data_root / "kalshi" / "markets"

    @property
    def kalshi_trades(self) -> Path:
        """Return the Kalshi trade parquet directory."""
        return self.data_root / "kalshi" / "trades"

    @property
    def polymarket_markets(self) -> Path:
        """Return the Polymarket market parquet directory."""
        return self.data_root / "polymarket" / "markets"

    @property
    def polymarket_trades(self) -> Path:
        """Return the Polymarket trade parquet directory."""
        return self.data_root / "polymarket" / "trades"


def repo_root() -> Path:
    """Return the repository root from this utility module location."""
    return Path(__file__).resolve().parents[2]


def _from_repo(path: str | Path, root: Path) -> Path:
    candidate = Path(path).expanduser()
    return candidate if candidate.is_absolute() else root / candidate


def resolve_paths(
    data_root: str | Path = "data",
    output_dir: str | Path | None = None,
) -> ForecastLabPaths:
    """Build canonical local input and output paths.

    Relative paths are interpreted from the repository root so commands behave
    consistently regardless of the caller's working directory. The frontend
    directory remains stable because it is the future UI's data contract;
    ``output_dir`` controls the larger analysis artifacts only.
    """
    root = repo_root()
    data_path = _from_repo(data_root, root)
    outputs = _from_repo(output_dir, root) if output_dir else root / "forecastlab" / "outputs"
    frontend_data = root / "forecastlab" / "frontend_data"
    outputs.mkdir(parents=True, exist_ok=True)
    frontend_data.mkdir(parents=True, exist_ok=True)
    return ForecastLabPaths(root, data_path, outputs, frontend_data)


def parquet_files(directory: Path) -> list[Path]:
    """Return all parquet files below a directory in deterministic order."""
    if not directory.exists():
        return []
    return sorted(path for path in directory.rglob("*.parquet") if path.is_file())


def duckdb_parquet_source(files: list[Path]) -> str:
    """Return a DuckDB ``read_parquet`` expression for validated local files."""
    quoted = ", ".join(f"'{str(path).replace(chr(39), chr(39) * 2)}'" for path in files)
    return f"read_parquet([{quoted}], union_by_name = true)"
