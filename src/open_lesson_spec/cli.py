from pathlib import Path

import typer

from .package_io import validate_package

app = typer.Typer(help="olsvalidate — schema validator cho Open Lesson Package v0.1")


@app.command()
def validate(
    package_dir: Path = typer.Argument(..., help="Đường dẫn tới thư mục package"),
):
    """Chạy các kiểm tra schema deterministic trên một Open Lesson Package."""
    results = validate_package(package_dir)

    for result in results:
        typer.echo(
            f"{result.severity}\t{result.check_id}\t{result.location}\t{result.evidence}"
        )

    errors = [r for r in results if r.severity == "error" and r.status == "open"]
    if errors:
        typer.echo(f"FAIL: {len(errors)} error(s), {len(results)} check(s) total")
        raise typer.Exit(code=1)

    typer.echo(f"OK: no schema errors ({len(results)} check(s) reported)")


if __name__ == "__main__":
    app()
